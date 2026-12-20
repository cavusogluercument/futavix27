using Xunit;
using Futavix.Core;
using Futavix.MatchEngine;
public class EngineTests {
    static Club Team(int strength) => new("Test",Enumerable.Range(1,11).Select(i=>new Player($"P{i}",strength,strength)));
    [Fact] public void Repeatable() => Assert.Equal(Engine.Simulate(Team(80),Team(70),27),Engine.Simulate(Team(80),Team(70),27));
    [Fact] public void StrongerAttackRaisesExpectation() => Assert.True(Engine.Simulate(Team(90),Team(70),1).HomeExpected > Engine.Simulate(Team(60),Team(70),1).HomeExpected);
    [Fact] public void InvalidLineup() => Assert.Throws<ArgumentException>(()=>new Club("Test",Array.Empty<Player>()));
    [Fact] public void NonnegativeScores() { for(int i=0;i<1000;i++){var r=Engine.Simulate(Team(80),Team(70),i); Assert.True(r.HomeGoals>=0 && r.AwayGoals>=0);} }
}
