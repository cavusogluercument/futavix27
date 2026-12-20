"""Original, deterministic squad management rules (not real football statistics)."""
import random

def eligible(players):
    return (any(p.position=='GK' and not p.injury_weeks for p in players)
            and sum(p.position!='GK' and not p.injury_weeks for p in players)>=10)

def select_lineup(players,roles,keep=False):
    """Return an eligible starting XI and reserves without altering the input."""
    if not eligible(players):raise ValueError('Not enough fit players: one goalkeeper and ten outfield players required')
    available=list(range(len(players)));chosen=[]
    for i,role in enumerate(roles):
        options=[j for j in available if not players[j].injury_weeks and (players[j].position=='GK')==(role=='GK')]
        j=i if keep and i in options else max(options,key=lambda j:(players[j].position==role,players[j].rating*0.7+players[j].fitness*0.3))
        chosen.append(j);available.remove(j)
    return [players[j] for j in chosen+available]

def update_fitness(roster,press,seed):
    """Tick existing injuries; at most one new, replaceable injury per club."""
    rng=random.Random(seed)
    eleven=roster[:11]
    for i,p in enumerate(roster):
        if p.injury_weeks:
            p.injury_weeks-=1
            p.fitness=min(100,p.fitness+5)
        elif i<11:p.fitness=max(50,p.fitness-5)
        else:p.fitness=min(100,p.fitness+2)
    candidates=[p for p in eleven if not p.injury_weeks and eligible([q for q in roster if q is not p])]
    if candidates:
        p=rng.choice(candidates)
        probability=0.10+max(0,80-p.fitness)/130+press/700
        if rng.random()<probability:
            p.injury_weeks=rng.randint(1,3)
            return p
    return None

def strength(roster):
    return max(1,min(100,round(sum(p.rating*(.75+p.fitness/400) for p in roster[:11])/11)))

def check_offer(player,fee,wage,years):
    if any(type(v) is not int for v in (fee,wage,years)) or fee<0 or wage<0 or not 2<=years<=5:
        raise ValueError('Enter nonnegative whole euro amounts and 2–5 seasons')
    return fee>=player.value and wage>=player.wage
