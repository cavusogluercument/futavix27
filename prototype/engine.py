"""Standalone deterministic career sandbox; all teams and players are fictional."""
from dataclasses import dataclass, field, asdict
import random, math, json
from pathlib import Path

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
    @property
    def rating(self):
        return round((self.attack+self.defense)/2)

def sample(lam, rng):
    p, k = 1., 0
    while p > math.exp(-lam):
        p *= rng.random()
        k += 1
    return k-1

def match(attack, defense, opponent, press, tempo, seed):
    rng = random.Random(seed)
    h = 1.4*math.exp((attack-opponent)/45+(tempo-50)/190)
    a = 1.15*math.exp((opponent-defense)/45-(press-50)/220)
    hg, ag = sample(h,rng), sample(a,rng)
    events = [(rng.randint(1,90),'North Harbour FC', 'Goal') for _ in range(hg)]
    events += [(rng.randint(1,90),'Opponent','Goal') for _ in range(ag)]
    return {'home':hg,'away':ag,'xgh':round(h,2),'xga':round(a,2),'events':sorted(events)}

NAMES=['Atlas City','Cedar Athletic','Marina United','Riverside FC','Ironvale Town','Summit Rovers','Westfield SC']
def make_players(seed=27, market=False):
    rng=random.Random(seed)
    first=['Emir','Luca','Milan','Noah','Arda','Leo','Mateo','Isaac','Ozan','Hugo','Deniz','Felix','Elias','Nico','Jonas','Tomas']
    last=['Stone','Alden','Kaya','Moretti','West','Vale','Cruz','Demir','Frost','Reed','Costa','Baker','Meyer','Rossi','Lane','Marin']
    positions=['GK','LB','CB','CB','RB','DM','CM','CM','LW','ST','RW','GK','CB','CM','ST','RW']
    return [Player(f'{first[i]} {last[(i+3 if market else i)%16]}',p,rng.randint(19,30),rng.randint(64,89),rng.randint(63,88),rng.randint(85,100),rng.randrange(450,2300,50)*1000,rng.randrange(4,19)*1000) for i,p in enumerate(positions[:8] if market else positions)]

@dataclass
class Career:
    week: int = 1
    budget: int = 12000000
    formation: str = '4-3-3'
    press: int = 65
    tempo: int = 65
    players: list = field(default_factory=make_players)
    market: list = field(default_factory=lambda:make_players(42,True))
    history: list = field(default_factory=list)
    ledger: list = field(default_factory=lambda:[('Opening balance',12000000)])
    standings: dict = field(default_factory=lambda:{n:[0,0,0,0,0,0,0] for n in ['North Harbour FC']+NAMES})
    @property
    def opponent(self): return NAMES[(self.week-1)%len(NAMES)]
    def simulate(self):
        if self.week > 14: raise ValueError('Season complete')
        eleven=self.players[:11]
        fitness=sum(p.fitness for p in eleven)/11
        attack=sum(p.attack for p in eleven)/11 * (0.75+fitness/400)
        defense=sum(p.defense for p in eleven)/11 * (0.75+fitness/400)
        # Formation trade-offs, intentionally uncalibrated.
        attack += {'4-3-3':3,'4-4-2':0,'4-2-3-1':1}[self.formation]
        defense += {'4-3-3':-1,'4-4-2':2,'4-2-3-1':3}[self.formation]
        result=match(attack,defense,72+(self.week%5)*2,self.press,self.tempo,2027+self.week)
        result.update(week=self.week,opponent=self.opponent)
        result['events']=[(minute,self.opponent if team=='Opponent' else team,kind) for minute,team,kind in result['events']]
        self.record('North Harbour FC',self.opponent,result['home'],result['away'])
        others=[n for n in NAMES if n!=self.opponent]
        rng=random.Random(2700+self.week)
        for i in range(0,6,2): self.record(others[i],others[i+1],rng.randrange(4),rng.randrange(4))
        self.history.append(result)
        self.week+=1
        for p in eleven: p.fitness=max(50,p.fitness-5)
        income=350000; wages=sum(p.wage for p in self.players)
        self.budget+=income-wages; self.ledger.extend([('Match income',income),('Weekly wages',-wages)])
        return result
    def record(self,a,b,ga,gb):
        for n,x,y in [(a,ga,gb),(b,gb,ga)]:
            row=self.standings[n]
            row[0]+=1; row[1]+=int(x>y); row[2]+=int(x==y); row[3]+=int(x<y)
            row[4]+=x; row[5]+=y; row[6]+=3 if x>y else int(x==y)
    def buy(self,index):
        p=self.market[index]
        if p.value > self.budget: raise ValueError('Insufficient funds')
        self.budget-=p.value; self.ledger.append(('Transfer: '+p.name,-p.value)); self.players.append(self.market.pop(index))
    def train(self,focus):
        if focus=='Recovery':
            for p in self.players:p.fitness=min(100,p.fitness+6)
        elif focus in ('Attack','Defense'):
            key=focus.lower()
            for p in self.players:
                setattr(p,key,min(100,getattr(p,key)+1)); p.fitness=max(50,p.fitness-3)
        else: raise ValueError('Unknown focus')
    def save(self,path):
        Path(path).write_text(json.dumps(asdict(self),indent=2),encoding='utf-8')
    @classmethod
    def load(cls,path):
        d=json.loads(Path(path).read_text(encoding='utf-8'))
        d['players']=[Player(**p) for p in d['players']]
        d['market']=[Player(**p) for p in d['market']]
        return cls(**d)
