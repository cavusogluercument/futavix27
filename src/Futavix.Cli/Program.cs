using Futavix.Core;
using Futavix.MatchEngine;
var home = new Club("Demo A", Enumerable.Range(1,11).Select(i=>new Player($"A{i}",82,78)));
var away = new Club("Demo B", Enumerable.Range(1,11).Select(i=>new Player($"B{i}",76,74)));
int seed = args.Length > 0 ? int.Parse(args[0]) : 27;
var r = Engine.Simulate(home,away,seed);
Console.WriteLine($"FUTAVIX 27 | {home.Name} {r.HomeGoals}-{r.AwayGoals} {away.Name} | expected goals {r.HomeExpected:F2}-{r.AwayExpected:F2} | seed {seed}");
