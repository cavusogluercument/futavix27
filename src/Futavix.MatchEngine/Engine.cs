using Futavix.Core;
namespace Futavix.MatchEngine;
public sealed record MatchResult(int HomeGoals, int AwayGoals, double HomeExpected, double AwayExpected);
public static class Engine
{
    public static MatchResult Simulate(Club home, Club away, int seed) {
        var rng = new Random(seed);
        double h = 1.4 * Math.Exp((home.Attack-away.Defense)/45.0);
        double a = 1.15 * Math.Exp((away.Attack-home.Defense)/45.0);
        return new(Sample(h,rng), Sample(a,rng),h,a);
    }
    private static int Sample(double lambda, Random rng) {
        double p=1, limit=Math.Exp(-lambda); int k=0;
        do { k++; p*=rng.NextDouble(); } while(p>limit);
        return k-1;
    }
}
