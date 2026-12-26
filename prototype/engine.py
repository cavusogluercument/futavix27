"""Deterministic, fictional football career simulation; coefficients are illustrative."""
from dataclasses import dataclass, field, asdict
from copy import deepcopy
import random, math, json
from pathlib import Path
from world import eligible,select_lineup,update_fitness,strength,check_offer

USER_CLUB='North Harbour FC'
NAMES=['Atlas City','Cedar Athletic','Marina United','Riverside FC','Ironvale Town','Summit Rovers','Westfield SC']
CLUBS=[USER_CLUB]+NAMES
FORMATIONS={'4-3-3':['GK','LB','CB','CB','RB','DM','CM','CM','LW','ST','RW'],
            '4-4-2':['GK','LB','CB','CB','RB','LW','CM','CM','RW','ST','ST'],
            '4-2-3-1':['GK','LB','CB','CB','RB','DM','CM','LW','CM','RW','ST']}
STRENGTH={n:72+i%5*2 for i,n in enumerate(NAMES)}

@dataclass
class Player:
    name: str
    position: str
    age: int
    attack: int
    defense: int
    fitness: int
    value: int
    wage: int
    source_id: str=''
    contract_years: int=4
    injury_weeks: int=0
    @property
    def rating(self):return round((self.attack+self.defense)/2)

def sample(lam,rng):
    p,k=1.,0
    while p>math.exp(-lam):
        p*=rng.random();k+=1
    return k-1

def expected_goals(attack, defense, opponent, press, tempo, home=True):
    """The same pre-match scoring rates used by the match simulator."""
    return ((1.4 if home else 1.15)*math.exp((attack-opponent)/45+(tempo-50)/190),
            (1.15 if home else 1.4)*math.exp((opponent-defense)/45-(press-50)/220))

def match(attack, defense, opponent, press, tempo, seed, home=True, club=USER_CLUB, opponent_name="Opponent"):
    """Return managed club/opponent score (home/away keys preserved for callers).
    The home argument affects the possession-independent home advantage."""
    rng=random.Random(seed)
    h,a=expected_goals(attack,defense,opponent,press,tempo,home)
    hg,ag=sample(h,rng),sample(a,rng)
    events=[(rng.randint(1,90),club,'Goal') for _ in range(hg)]
    events += [(rng.randint(1,90),opponent_name,'Goal') for _ in range(ag)]
    return {'home':hg,'away':ag,'xgh':round(h,2),'xga':round(a,2),'events':sorted(events)}

def fixtures(clubs=None):
    """Circle method: each pair meets once per half, with reversed venues."""
    ring=list(CLUBS if clubs is None else clubs);first=[]
    if len(ring)%2:ring.append(None)
    for r in range(len(ring)-1):
        pairs=[]
        for i in range(len(ring)//2):
            a,b=ring[i],ring[-1-i]
            if (r+i)%2:a,b=b,a
            if a is not None and b is not None:pairs.append((a,b))
        first.append(pairs)
        ring=[ring[0],ring[-1],*ring[1:-1]]
    return first+[[(b,a) for a,b in pairs] for pairs in first]

def legacy_fixtures():
    """Preserve the original alpha pairing for an imported in-progress season."""
    rounds=[]
    for r in range(14):
        opponent=NAMES[r%7];others=[n for n in NAMES if n!=opponent]
        rounds.append([(USER_CLUB,opponent)]+[(others[i],others[i+1]) for i in range(0,6,2)])
    return rounds

def make_players(seed=27,market=False):
    rng=random.Random(seed)
    first=['Emir','Luca','Milan','Noah','Arda','Leo','Mateo','Isaac','Ozan','Hugo','Deniz','Felix','Elias','Nico','Jonas','Tomas']
    last=['Stone','Alden','Kaya','Moretti','West','Vale','Cruz','Demir','Frost','Reed','Costa','Baker','Meyer','Rossi','Lane','Marin']
    positions=['GK','LB','CB','CB','RB','DM','CM','CM','LW','ST','RW','GK','CB','CM','ST','RW']
    return [Player(f'{first[i]} {last[(i+3 if market else i)%16]}',p,rng.randint(19,30),rng.randint(64,89),rng.randint(63,88),rng.randint(85,100),rng.randrange(450,2300,50)*1000,rng.randrange(4,19)*1000) for i,p in enumerate(positions[:8] if market else positions)]

def standings(clubs=None):return {n:[0,0,0,0,0,0,0] for n in (CLUBS if clubs is None else clubs)}

@dataclass
class Career:
    week: int=1
    budget: int=12000000
    formation: str='4-3-3'
    press: int=65
    tempo: int=65
    players: list=field(default_factory=make_players)
    market: list=field(default_factory=lambda:make_players(42,True))
    history: list=field(default_factory=list)
    ledger: list=field(default_factory=lambda:[('Opening balance',12000000)])
    standings: dict=field(default_factory=standings)
    season: int=2026
    results: list=field(default_factory=list)
    archives: list=field(default_factory=list)
    legacy_schedule: bool=False
    sessions: int=0
    club: str=USER_CLUB
    league_name: str="Demo League"
    club_strengths: dict=field(default_factory=lambda:{USER_CLUB:78,**STRENGTH})
    data_manifest: dict=field(default_factory=dict)
    rivals: dict=field(default_factory=dict)
    rival_budgets: dict=field(default_factory=dict)
    news: list=field(default_factory=list)
    other_leagues: dict=field(default_factory=dict)

    def __post_init__(self):
        # Only the built-in fictional league gets generated opposition identities.
        # Old imported data packs keep their static historical strength summaries.
        if not self.rivals and not self.data_manifest and self.club==USER_CLUB and set(self.club_strengths)==set(CLUBS):
            self.rivals={}
            for i,name in enumerate(NAMES):
                squad=make_players(100+i)
                for j,p in enumerate(squad):
                    p.name=f'{name.split()[0]} {p.name}';p.source_id=f'fictional-rival-{i}-{j}'
                self.rivals[name]=squad
            self.rival_budgets={n:12000000 for n in self.rivals}
        for n in self.rivals:self.rival_budgets.setdefault(n,12000000)

    def log(self,category,message):
        self.news.append(dict(season=self.season,week=self.week,category=category,message=message))

    def prepare_lineup(self):
        self.players=select_lineup(self.players,FORMATIONS[self.formation],keep=True)

    def renew(self,index,wage,years):
        if not 0<=index<len(self.players):raise ValueError('Select a squad player')
        p=self.players[index]
        if not check_offer(p,p.value,wage,years):return False
        if max(0,wage-p.wage)*4>max(0,self.budget):raise ValueError('Insufficient wage reserve')
        p.wage=wage;p.contract_years=years
        self.log('Contract',f'{p.name} renewed for {years} seasons')
        return True

    def transfer_offer(self,seller,index,fee,wage,years):
        if len(self.players)>=60:raise ValueError('Squad limit is 60 players')
        external=None
        if seller is not None and '::' in seller:
            league,club=seller.split('::',1)
            external=self.other_leagues.get(league)
            if external is None or club not in external.get('rosters',{}):raise ValueError('Unknown seller')
            seller=club
        pool=self.market if seller is None else self.rivals.get(seller) if external is None else external['rosters'][seller]
        if pool is None or not 0<=index<len(pool):raise ValueError('Select an available player')
        p=pool[index]
        if not check_offer(p,fee,wage,years):
            self.log('Transfer',f'Offer for {p.name} rejected: asking fee or wage not met');return False
        if fee+4*wage>self.budget:raise ValueError('Insufficient transfer and four-week wage reserve')
        if seller is not None and not eligible([q for q in pool if q is not p]):
            self.log('Transfer',f'{seller} refused to weaken the eligible squad');return False
        pool.pop(index);p.wage=wage;p.contract_years=years
        self.players.append(p);self.budget-=fee;self.ledger.append(('Transfer: '+p.name,-fee))
        if external is not None:external['budgets'][seller]+=fee
        elif seller is not None:self.rival_budgets[seller]+=fee
        self.log('Transfer',f'{p.name} joined from {seller or "free-agent pool"} for EUR {fee:,}')
        return True
    def external_roster(self,league,club):
        state=self.other_leagues[league]
        return state.get('rosters',{}).get(club,[])

    def sell(self,index):
        if not 0<=index<len(self.players):raise ValueError('Select a squad player')
        p=self.players[index]
        if not eligible([q for q in self.players if q is not p]):raise ValueError('Sale would leave too few eligible players')
        bidders=[n for n in self.rivals if self.rival_budgets[n]>=p.value and len(self.rivals[n])<60]
        if not bidders:raise ValueError('No rival has the funds and roster space')
        buyer=max(bidders,key=lambda n:self.rival_budgets[n])
        self.players.pop(index);self.prepare_lineup();self.rivals[buyer].append(p)
        self.rival_budgets[buyer]-=p.value;self.budget+=p.value;self.ledger.append(('Sale: '+p.name,p.value))
        p.contract_years=max(2,p.contract_years)
        self.log('Transfer',f'{p.name} sold to {buyer} for EUR {p.value:,}')
        return buyer

    def rival_week(self):
        # AI selects fit players, trains reserves and updates the strength used by fixtures.
        for name,roster in self.rivals.items():
            roster[:]=select_lineup(roster,FORMATIONS['4-3-3'])
            self.club_strengths[name]=strength(roster)

    def advance_rivals(self):
        for name,roster in self.rivals.items():
            # The counterpart fixture was actually played this week.
            home=any(a==name for a,b in self.schedule[self.week-1])
            self.rival_budgets[name]+=(350000 if home else 150000)-sum(p.wage for p in roster)
            p=update_fitness(roster,60,f'{self.season}:{self.week}:{name}:injury')
            if p:self.log('Medical',f'{name}: {p.name} unavailable for {p.injury_weeks} weeks')
            for p in roster[11:]:
                if not p.injury_weeks and p.age<=25:p.attack=min(100,p.attack+int(self.week%4==0))
        # Every fourth week one solvent rival may acquire a free agent.
        if self.week%4==0 and self.market:
            for name in sorted(self.rivals,key=lambda n:self.rival_budgets[n],reverse=True):
                roster=self.rivals[name];candidates=[p for p in self.market if p.value+4*p.wage<=self.rival_budgets[name] and p.rating>min(q.rating for q in roster)]
                if len(roster)<22 and candidates:
                    p=max(candidates,key=lambda q:q.rating);self.market.remove(p);roster.append(p);p.contract_years=3
                    self.rival_budgets[name]-=p.value;self.log('Transfer',f'{name} signed {p.name} from the market');break


    @property
    def schedule(self):return legacy_fixtures() if self.legacy_schedule else fixtures(self.club_strengths)
    @property
    def finished(self):return self.week>len(self.schedule)
    @property
    def season_label(self):return f'{self.season}/{str(self.season+1)[-2:]}'
    @property
    def next_pair(self):
        if self.finished:return None
        return next(p for p in self.schedule[self.week-1] if self.club in p)
    @property
    def opponent(self):return next((n for n in (self.next_pair or ()) if n!=self.club),'Season complete')
    @property
    def home(self):return bool(self.next_pair and self.next_pair[0]==self.club)
    @property
    def ranking(self):return sorted(self.standings.items(),key=lambda q:(-q[1][-1],-(q[1][4]-q[1][5]),-q[1][4],q[0]))
    def match_preview(self):
        """Read-only tactical report; calling it never advances the career or changes a lineup."""
        if self.finished:return None
        eleven=select_lineup(self.players,FORMATIONS[self.formation],keep=True)[:11]
        fitness=sum(p.fitness for p in eleven)/11
        misplaced=sum(p.position!=role for p,role in zip(eleven,FORMATIONS[self.formation]))
        penalty=misplaced*0.7
        attack=sum(p.attack for p in eleven)/11*(0.75+fitness/400)-penalty
        defense=sum(p.defense for p in eleven)/11*(0.75+fitness/400)-penalty
        attack+={'4-3-3':3,'4-4-2':0,'4-2-3-1':1}[self.formation]
        defense+={'4-3-3':-1,'4-4-2':2,'4-2-3-1':3}[self.formation]
        opponent_strength=(strength(select_lineup(self.rivals[self.opponent],FORMATIONS['4-3-3']))
                           if self.opponent in self.rivals else self.club_strengths[self.opponent])
        xg_for,xg_against=expected_goals(attack,defense,opponent_strength,self.press,self.tempo,self.home)
        notes=[]
        if misplaced:notes.append(f'{misplaced} starter(s) are outside their natural role; review the lineup.')
        if fitness<80:notes.append('Starting XI fitness is below 80%; recovery training may help.')
        if self.press>=80:notes.append('High pressing increases fatigue and injury risk after the match.')
        if xg_against>xg_for:notes.append('Opponent has the stronger expected scoring rate; consider a defensive shape.')
        if not notes:notes.append('Lineup is fit and balanced. Adjust tempo and pressing to suit your plan.')
        return dict(opponent=self.opponent,venue='Home' if self.home else 'Away',
                    xg_for=round(xg_for,2),xg_against=round(xg_against,2),
                    fitness=round(fitness),misplaced=misplaced,notes=notes)
    def swap(self, a, b):
        if not (0<=a<len(self.players) and 0<=b<len(self.players)):raise ValueError('Invalid player selection')
        if (a<11 and self.players[b].injury_weeks) or (b<11 and self.players[a].injury_weeks):raise ValueError('Injured players cannot start')
        # The first starting slot must remain occupied by a goalkeeper.
        if (a==0 and self.players[b].position!='GK') or (b==0 and self.players[a].position!='GK'):
            raise ValueError('The goalkeeper slot requires a goalkeeper')
        if a==0 and 0<b<11 or b==0 and 0<a<11:raise ValueError('Choose a reserve goalkeeper instead')
        if (0<a<11 and self.players[b].position=='GK') or (0<b<11 and self.players[a].position=='GK'):
            raise ValueError('Goalkeepers cannot occupy outfield starting slots')
        self.players[a],self.players[b]=self.players[b],self.players[a]
    def simulate(self):
        if self.finished:raise ValueError('Season complete; start the next season')
        self.prepare_lineup();self.rival_week();self.club_strengths[self.club]=strength(self.players)
        eleven=self.players[:11]
        if len(eleven)!=11 or eleven[0].position!='GK' or any(p.position=='GK' for p in eleven[1:]):
            raise ValueError('Starting lineup needs one goalkeeper and ten outfield players')
        fitness=sum(p.fitness for p in eleven)/11
        out_of_position=sum(p.position!=role for p,role in zip(eleven,FORMATIONS[self.formation]))
        penalty=out_of_position*0.7
        attack=sum(p.attack for p in eleven)/11*(0.75+fitness/400)-penalty
        defense=sum(p.defense for p in eleven)/11*(0.75+fitness/400)-penalty
        attack+={'4-3-3':3,'4-4-2':0,'4-2-3-1':1}[self.formation]
        defense+={'4-3-3':-1,'4-4-2':2,'4-2-3-1':3}[self.formation]
        result=match(attack,defense,self.club_strengths[self.opponent],self.press,self.tempo,self.season*100+self.week,self.home,self.club,self.opponent)
        result.update(week=self.week,opponent=self.opponent,venue='Home' if self.home else 'Away')
        rng=random.Random(self.season*1000+self.week)
        for a,b in self.schedule[self.week-1]:
            if self.club in (a,b):
                ga,gb=(result['home'],result['away']) if a==self.club else (result['away'],result['home'])
            else:
                ga=sample(1.4*math.exp((self.club_strengths[a]-self.club_strengths[b])/45),rng)
                gb=sample(1.15*math.exp((self.club_strengths[b]-self.club_strengths[a])/45),rng)
            self.record(a,b,ga,gb)
            self.results.append({'week':self.week,'home':a,'away':b,'home_goals':ga,'away_goals':gb})
        self.history.append(result)
        income=350000 if self.home else 150000
        wages=sum(p.wage for p in self.players)
        self.budget+=income-wages;self.ledger.extend([('Match income',income),('Weekly wages',-wages)])
        injured=update_fitness(self.players,self.press,f"{self.season}:{self.week}:{self.club}:injury")
        if injured:self.log("Medical",f"{injured.name} unavailable for {injured.injury_weeks} weeks")
        self.advance_rivals()
        self.advance_other_leagues()
        self.week+=1;self.sessions=0
        return result
    def advance_other_leagues(self):
        for league,state in self.other_leagues.items():
            rounds=fixtures(state['strengths'])
            if self.week>len(rounds):continue
            for club,roster in state.get('rosters',{}).items():
                roster[:]=select_lineup(roster,FORMATIONS['4-3-3'])
                state['strengths'][club]=strength(roster)
            rng=random.Random(f'{self.season}:{self.week}:{league}')
            for home,away in rounds[self.week-1]:
                a,b=state['strengths'][home],state['strengths'][away]
                ga=sample(1.4*math.exp((a-b)/45),rng)
                gb=sample(1.15*math.exp((b-a)/45),rng)
                for name,x,y in ((home,ga,gb),(away,gb,ga)):
                    row=state['standings'][name]
                    row[0]+=1;row[1]+=int(x>y);row[2]+=int(x==y);row[3]+=int(x<y)
                    row[4]+=x;row[5]+=y;row[6]+=3 if x>y else int(x==y)
                state['results'].append(dict(week=self.week,home=home,away=away,home_goals=ga,away_goals=gb))
                for club,is_home in ((home,True),(away,False)):
                    roster=state.get('rosters',{}).get(club)
                    if roster is None:continue  # Older saves contain only strength summaries.
                    state['budgets'][club]+= (350000 if is_home else 150000)-sum(p.wage for p in roster)
                    for p in roster:
                        if p.injury_weeks:p.injury_weeks-=1;p.fitness=min(100,p.fitness+5)
                        elif p in roster[:11]:p.fitness=max(50,p.fitness-5)
                        else:p.fitness=min(100,p.fitness+2)
        # One background club may sign a free agent every fourth matchweek.
        if self.week%4==0 and self.market:
            for league,state in sorted(self.other_leagues.items()):
                for club,roster in sorted(state.get('rosters',{}).items()):
                    if len(roster)>=22:continue
                    budget=state['budgets'][club]
                    candidates=[p for p in self.market if p.value+4*p.wage<=budget
                                and p.rating>min(q.rating for q in roster)]
                    if candidates:
                        player=max(candidates,key=lambda p:(p.rating,-p.value,p.source_id))
                        self.market.remove(player);roster.append(player)
                        state['budgets'][club]-=player.value
                        self.log('Transfer',f'{club} ({league}) signed {player.name} from the free-agent pool')
                        return
    def record(self,a,b,ga,gb):
        for n,x,y in [(a,ga,gb),(b,gb,ga)]:
            row=self.standings[n];row[0]+=1;row[1]+=int(x>y);row[2]+=int(x==y);row[3]+=int(x<y)
            row[4]+=x;row[5]+=y;row[6]+=3 if x>y else int(x==y)
    def next_season(self):
        if not self.finished:raise ValueError('Finish the current season first')
        retained=[p for p in self.players if p.contract_years>1]
        if not (any(p.position=='GK' for p in retained) and sum(p.position!='GK' for p in retained)>=10):
            raise ValueError('Renew or recruit enough players before starting the next season')
        self.archives.append({'season':self.season,'standings':self.standings,'results':self.results,
                              'history':self.history,'legacy_schedule':self.legacy_schedule,
                              'other_leagues':{league:{**deepcopy(state),'rosters':{club:[asdict(p) for p in roster]
                                  for club,roster in state.get('rosters',{}).items()}}
                                  for league,state in self.other_leagues.items()}})
        for state in self.other_leagues.values():
            state['standings']=standings(state['strengths']);state['results']=[]
            for roster in state.get('rosters',{}).values():
                for p in roster:p.age+=1;p.fitness=100;p.injury_weeks=0;p.contract_years=max(2,p.contract_years-1)
        self.season+=1;self.week=1;self.standings=standings(self.club_strengths);self.results=[];self.history=[]
        self.legacy_schedule=False;self.sessions=0
        expired=[p for p in self.players if p.contract_years<=1]
        self.players=retained
        for p in expired:
            p.contract_years=4;self.market.append(p);self.log('Contract',f'{p.name} left at contract expiry')
        for p in self.players:p.age+=1;p.fitness=100;p.injury_weeks=0;p.contract_years-=1
        for p in self.market:p.age+=1;p.injury_weeks=0
        for name,roster in self.rivals.items():
            for p in roster:
                p.age+=1;p.fitness=100;p.injury_weeks=0;p.contract_years=max(2,p.contract_years-1)
        self.prepare_lineup();self.rival_week()
    def buy(self,index):
        # Compatibility helper: submit the listed fee and wage for four seasons.
        if not 0<=index<len(self.market):raise ValueError('Select a valid player')
        p=self.market[index]
        return self.transfer_offer(None,index,p.value,p.wage,4)
    def train(self,focus):
        if self.finished:raise ValueError('Season complete')
        if self.sessions>=2:raise ValueError('Two training sessions allowed per matchweek')
        if focus=='Recovery':
            for p in self.players:p.fitness=min(100,p.fitness+6)
        elif focus in ('Attack','Defense'):
            key=focus.lower()
            for p in self.players:
                if not p.injury_weeks:setattr(p,key,min(100,getattr(p,key)+1));p.fitness=max(50,p.fitness-3)
        else:raise ValueError('Unknown focus')
        self.sessions+=1
    def save(self,path):
        """JSON compatibility export."""
        Path(path).write_text(json.dumps(asdict(self),indent=2),encoding='utf-8')
    @classmethod
    def from_dict(cls,d):
        d=dict(d)
        if 'season' not in d:
            d['legacy_schedule']=bool(d.get('history'))
            d['results']=[{'week':r['week'],'home':USER_CLUB,'away':r['opponent'],
                           'home_goals':r['home'],'away_goals':r['away']} for r in d.get('history',[])]
            for r in d.get('history',[]):r.setdefault('venue','Home')
        d['players']=[Player(**p) for p in d['players']]
        d['market']=[Player(**p) for p in d['market']]
        if 'rivals' in d:d['rivals']={n:[Player(**p) for p in roster] for n,roster in d['rivals'].items()}
        for state in d.get('other_leagues',{}).values():
            if 'rosters' in state:state['rosters']={n:[Player(**p) for p in roster] for n,roster in state['rosters'].items()}
        career=cls(**d);career.validate()
        return career
    def validate(self):
        if self.club not in self.club_strengths or not 2<=len(self.club_strengths)<=40 or len(self.club_strengths)%2 or any(type(v) is not int or not 1<=v<=100 for v in self.club_strengths.values()):
            raise ValueError('Invalid league configuration')
        if self.legacy_schedule and (self.club!=USER_CLUB or set(self.club_strengths)!=set(CLUBS)):
            raise ValueError('Invalid legacy league')
        if not 1<=self.week<=len(self.schedule)+1 or self.formation not in FORMATIONS or not 0<=self.press<=100 or not 0<=self.tempo<=100:
            raise ValueError('Invalid career settings')
        if not 0<=self.sessions<=2 or len(self.players)<11 or set(self.standings)!=set(self.club_strengths):
            raise ValueError('Invalid career state')
        if set(self.rivals)-set(self.club_strengths) or self.club in self.rivals or set(self.rival_budgets)!=set(self.rivals):raise ValueError('Invalid rival clubs')
        all_players=self.players+self.market+[p for roster in self.rivals.values() for p in roster]
        all_players += [p for state in self.other_leagues.values() for roster in state.get('rosters',{}).values() for p in roster]
        ids=[p.source_id for p in all_players if p.source_id]
        if len(set(ids))!=len(ids):raise ValueError('Duplicate player source identity')
        if any(not eligible(roster) for roster in self.rivals.values()):raise ValueError('Invalid rival lineup')
        for p in all_players:
            if not isinstance(p.name,str) or not p.name or not (1<=p.attack<=100 and 1<=p.defense<=100 and 0<=p.fitness<=100 and p.age>=16 and p.value>=0 and p.wage>=0 and type(p.contract_years) is int and 1<=p.contract_years<=5 and type(p.injury_weeks) is int and 0<=p.injury_weeks<=3):
                raise ValueError('Invalid player record')
        if len(self.history)!=self.week-1 or any(len(v)!=7 for v in self.standings.values()):
            raise ValueError('Inconsistent matchweek history')
        for name,state in self.other_leagues.items():
            strengths=state['strengths'];table=state['standings'];results=state['results']
            if name==self.league_name or len(strengths)%2 or not 2<=len(strengths)<=40 or set(table)!=set(strengths):raise ValueError('Invalid background league')
            if any(type(v) is not int or not 1<=v<=100 for v in strengths.values()):raise ValueError('Invalid background strengths')
            if any(len(row)!=7 or row[0]!=min(self.week-1,len(fixtures(strengths))) for row in table.values()):raise ValueError('Invalid background standings')
            if len(results)!=min(self.week-1,len(fixtures(strengths)))*len(strengths)//2:raise ValueError('Invalid background results')
            if 'rosters' in state:
                if set(state['rosters'])!=set(strengths) or set(state['budgets'])!=set(strengths):raise ValueError('Invalid background rosters')
                for roster in state['rosters'].values():
                    if not eligible(roster):raise ValueError('Invalid background squad')
    @classmethod
    def load(cls,path):return cls.from_dict(json.loads(Path(path).read_text(encoding='utf-8')))
