"""Deterministic, fictional football career simulation; coefficients are illustrative."""
from dataclasses import dataclass, field, asdict
import random, math, json
from pathlib import Path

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
    @property
    def rating(self):return round((self.attack+self.defense)/2)

def sample(lam,rng):
    p,k=1.,0
    while p>math.exp(-lam):
        p*=rng.random();k+=1
    return k-1

def match(attack, defense, opponent, press, tempo, seed, home=True, club=USER_CLUB, opponent_name="Opponent"):
    """Return managed club/opponent score (home/away keys preserved for callers).
    The home argument affects the possession-independent home advantage."""
    rng=random.Random(seed)
    h=(1.4 if home else 1.15)*math.exp((attack-opponent)/45+(tempo-50)/190)
    a=(1.15 if home else 1.4)*math.exp((opponent-defense)/45-(press-50)/220)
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
    def swap(self, a, b):
        if not (0<=a<len(self.players) and 0<=b<len(self.players)):raise ValueError('Invalid player selection')
        # The first starting slot must remain occupied by a goalkeeper.
        if (a==0 and self.players[b].position!='GK') or (b==0 and self.players[a].position!='GK'):
            raise ValueError('The goalkeeper slot requires a goalkeeper')
        if a==0 and 0<b<11 or b==0 and 0<a<11:raise ValueError('Choose a reserve goalkeeper instead')
        if (0<a<11 and self.players[b].position=='GK') or (0<b<11 and self.players[a].position=='GK'):
            raise ValueError('Goalkeepers cannot occupy outfield starting slots')
        self.players[a],self.players[b]=self.players[b],self.players[a]
    def simulate(self):
        if self.finished:raise ValueError('Season complete; start the next season')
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
        for p in eleven:p.fitness=max(50,p.fitness-5)
        for p in self.players[11:]:p.fitness=min(100,p.fitness+2)
        self.week+=1;self.sessions=0
        return result
    def record(self,a,b,ga,gb):
        for n,x,y in [(a,ga,gb),(b,gb,ga)]:
            row=self.standings[n];row[0]+=1;row[1]+=int(x>y);row[2]+=int(x==y);row[3]+=int(x<y)
            row[4]+=x;row[5]+=y;row[6]+=3 if x>y else int(x==y)
    def next_season(self):
        if not self.finished:raise ValueError('Finish the current season first')
        self.archives.append({'season':self.season,'standings':self.standings,'results':self.results,
                              'history':self.history,'legacy_schedule':self.legacy_schedule})
        self.season+=1;self.week=1;self.standings=standings(self.club_strengths);self.results=[];self.history=[]
        self.legacy_schedule=False;self.sessions=0
        for p in self.players:p.age+=1;p.fitness=100
        for p in self.market:p.age+=1
    def buy(self,index):
        if not 0<=index<len(self.market):raise ValueError('Select a valid player')
        p=self.market[index]
        if p.value>self.budget:raise ValueError('Insufficient funds')
        self.budget-=p.value;self.ledger.append(('Transfer: '+p.name,-p.value));self.players.append(self.market.pop(index))
    def train(self,focus):
        if self.finished:raise ValueError('Season complete')
        if self.sessions>=2:raise ValueError('Two training sessions allowed per matchweek')
        if focus=='Recovery':
            for p in self.players:p.fitness=min(100,p.fitness+6)
        elif focus in ('Attack','Defense'):
            key=focus.lower()
            for p in self.players:setattr(p,key,min(100,getattr(p,key)+1));p.fitness=max(50,p.fitness-3)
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
        for p in self.players+self.market:
            if not isinstance(p.name,str) or not p.name or not (1<=p.attack<=100 and 1<=p.defense<=100 and 0<=p.fitness<=100 and p.age>=16 and p.value>=0 and p.wage>=0):
                raise ValueError('Invalid player record')
        if len(self.history)!=self.week-1 or any(len(v)!=7 for v in self.standings.values()):
            raise ValueError('Inconsistent matchweek history')
    @classmethod
    def load(cls,path):return cls.from_dict(json.loads(Path(path).read_text(encoding='utf-8')))
