from fractions import Fraction
from typing import List

try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError:
    plt = None

GameState = tuple[int, int]
GameStateAndBet = tuple[int, int, int]
BetSize = int
Probability = Fraction

ONE = Fraction(1, 1)
ZERO = Fraction(0, 1)

# {state: optimal_bet_size}
state_memo: dict[GameState, BetSize] = {}
# {(state, bet_size): win_prob}
state_bet_memo: dict[tuple[GameState, BetSize], Probability] = {}
def prob_win(state, bet_size):
    assert bet_size < state[0], f"Got {bet_size=} in {state=}"
    state_and_bet = (state, bet_size)
    def update_memo(ans):
        state_bet_memo[state_and_bet] = ans
        return ans
    
    if state_and_bet in state_bet_memo:
        return state_bet_memo[state_and_bet]
    
    # base case
    if state[0] <= 1:
        return update_memo(ONE)
    if state[1] <= 1:
        return update_memo(ZERO)
    
    # probability that opponent says "yes" = fraction of bet pool in remaining pool
    bet_yes_prob = Fraction(bet_size, state[0])
    bet_no_prob = ONE - bet_yes_prob
    # bet pays off - opponent says "yes" and we reduce our pool to the bet size
    # this is the game from the opponent's perspective in that case
    bet_yes_opp_state = (state[1], bet_size)
    # bet doesn't pay off - opponent says "no" and we reduce our pool by the bet size
    # this is the game from the opponent's perspective in that case
    bet_no_opp_state = (state[1], state[0] - bet_size)

    # probability that opponent wins in each of the cases when using their best strategy
    bet_yes_loss_prob = prob_win(bet_yes_opp_state, get_best_bet_size(bet_yes_opp_state))
    bet_no_loss_prob = prob_win(bet_no_opp_state, get_best_bet_size(bet_no_opp_state))
    
    # probability of winning is sum of the probability that the opponent doesn't win when using the best strategy in each of the cases
    ans = bet_yes_prob * (ONE - bet_yes_loss_prob) + bet_no_prob * (ONE - bet_no_loss_prob)

    assert ZERO <= ans <= ONE, f"{ans=}"
    return update_memo(ans)

def get_best_bet_size(state):
    def update_memo(ans):
        state_memo[state] = ans
        return ans
    
    if state in state_memo:
        return state_memo[state]
    
    best_bet_size = None
    best_prob_win = Fraction(-1, 1)
    for bet_size in range(1, state[0]):
        bet_prob_win = prob_win(state, bet_size)
        if bet_prob_win > best_prob_win:
            best_prob_win = bet_prob_win
            best_bet_size = bet_size
    return update_memo(best_bet_size)

def get_win_probability(state: GameState) -> Probability:
    if state[0] <= 1:
        return ONE
    if state[1] <= 1:
        return ZERO
    best_bet = get_best_bet_size(state)
    return prob_win(state, best_bet)

def format_probability(value: Probability) -> str:
    numerator, denominator = value.numerator, value.denominator
    frac_display = str(numerator) if denominator == 1 else f"{numerator}/{denominator}"
    decimal_display = f"{float(value):.2f}"
    return f"{frac_display}\n({decimal_display})"

def visualize_scenario(scenario: GameState) -> None:
    if plt is None:
        print("matplotlib is not installed; skipping the heatmap. Install it with `pip install matplotlib` to see the visualization.")
        return

    max_size = max(scenario)
    probability_grid: List[List[float]] = []
    fraction_grid: List[List[Probability]] = []
    for our_pool in range(1, max_size + 1):
        probability_row: List[float] = []
        fraction_row: List[Probability] = []
        for opponent_pool in range(1, max_size + 1):
            state = (our_pool, opponent_pool)
            win_probability = get_win_probability(state)
            probability_row.append(float(win_probability))
            fraction_row.append(win_probability)
        probability_grid.append(probability_row)
        fraction_grid.append(fraction_row)

    fig_size = max(6, max_size * 0.4)
    fig, ax = plt.subplots(figsize=(fig_size, fig_size))
    heatmap = ax.imshow(probability_grid, cmap="RdBu", vmin=0, vmax=1, origin="lower")
    ax.set_xticks(range(max_size))
    ax.set_yticks(range(max_size))
    ax.set_xticklabels(range(1, max_size + 1))
    ax.set_yticklabels(range(1, max_size + 1))
    ax.set_xlabel("Opponent pool size")
    ax.set_ylabel("Our pool size")
    ax.set_title(f"Win probability heatmap up to {max_size} objects")
    fig.colorbar(heatmap, ax=ax, label="Win probability (blue = better)")

    for i in range(max_size):
        for j in range(max_size):
            prob_value = probability_grid[i][j]
            text_color = "white" if prob_value < 0.25 or prob_value > 0.75 else "black"
            ax.text(j, i, format_probability(fraction_grid[i][j]), ha="center", va="center", color=text_color, fontsize=6)

    plt.tight_layout()
    plt.show()
    plt.savefig(f"win_probability_heatmap_{max_size}.png")

if __name__ == "__main__":
    scenario = (20, 20)
    best_bet = get_best_bet_size(scenario)
    p = prob_win(scenario, best_bet)
    print(f"Best chance of winning in scenario {scenario} is {p} (~{float(p):.2f}) with bet size of {best_bet}")
    visualize_scenario(scenario)
    

    

