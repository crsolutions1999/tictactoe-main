// Asks the Python AI microservice for the computer's move.
using TicTacToe.Models;

namespace TicTacToe.Services;

public class ComputerPlayer(HttpClient http, ILogger<ComputerPlayer> log)
{
    public const string Name = "computer";

    // The computer account has an empty password hash, so nobody can log in as it
    public static bool Is(User user) => user.PasswordHash == "" &&
        user.Username.Equals(Name, StringComparison.OrdinalIgnoreCase);

    public async Task<int> ChooseSquare(string[] board, string mark)
    {
        try
        {
            var response = await http.PostAsJsonAsync("move", new { board, mark });
            response.EnsureSuccessStatusCode();
            var reply = await response.Content.ReadFromJsonAsync<Reply>();
            return reply!.Position;
        }
        catch (Exception e)
        {
            // Keep the game playable if the AI service is down
            log.LogError(e, "AI service failed; playing a random square");
            var free = Enumerable.Range(0, 9).Where(i => board[i] == "").ToArray();
            return free[Random.Shared.Next(free.Length)];
        }
    }

    private record Reply(int Position);
}
