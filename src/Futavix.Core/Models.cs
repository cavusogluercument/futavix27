namespace Futavix.Core;
public sealed record Player(string Name, int Attack, int Defense)
{
    public void Validate() { if (string.IsNullOrWhiteSpace(Name) || Attack is < 1 or > 100 || Defense is < 1 or > 100) throw new ArgumentException("Invalid player"); }
}
public sealed class Club
{
    public string Name { get; }
    public double Attack { get; }
    public double Defense { get; }
    public Club(string name, IEnumerable<Player> lineup) {
        var players = lineup.ToArray();
        if (string.IsNullOrWhiteSpace(name) || players.Length != 11) throw new ArgumentException("A club requires a name and 11 starters");
        foreach (var p in players) p.Validate();
        Name = name; Attack = players.Average(p => p.Attack); Defense = players.Average(p => p.Defense);
    }
}
