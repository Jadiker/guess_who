import math
from fractions import Fraction
from typing import List, Optional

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

def get_cached_probability(state: GameState) -> Optional[Probability]:
    best_bet = state_memo.get(state)
    if best_bet is None:
        return None
    return state_bet_memo.get((state, best_bet))

def get_cached_bet_size(state: GameState) -> Optional[BetSize]:
    return state_memo.get(state)

def format_probability(value: Optional[Probability]) -> str:
    if value is None:
        return "?"
    numerator, denominator = value.numerator, value.denominator
    frac_display = str(numerator) if denominator == 1 else f"{numerator}/{denominator}"
    decimal_display = f"{float(value):.2f}"
    return f"{frac_display}\n({decimal_display})"

def format_bet_size(value: Optional[BetSize]) -> str:
    return "?" if value is None else str(value)

def visualize_scenario(scenario: GameState) -> None:
    if plt is None:
        print("matplotlib is not installed; skipping the heatmap. Install it with `pip install matplotlib` to see the visualization.")
        return

    max_size = max(scenario)
    probability_grid: List[List[float]] = []
    fraction_grid: List[List[Optional[Probability]]] = []
    bet_size_grid: List[List[Optional[BetSize]]] = []

    for our_pool in range(1, max_size + 1):
        probability_row: List[float] = []
        fraction_row: List[Optional[Probability]] = []
        bet_row: List[Optional[BetSize]] = []
        for opponent_pool in range(1, max_size + 1):
            state = (our_pool, opponent_pool)
            best_bet = get_cached_bet_size(state)
            win_probability = get_cached_probability(state)
            bet_row.append(best_bet)
            fraction_row.append(win_probability)
            probability_row.append(math.nan if win_probability is None else float(win_probability))
        probability_grid.append(probability_row)
        fraction_grid.append(fraction_row)
        bet_size_grid.append(bet_row)

    fig_size = max(6, max_size * 0.4)
    probability_cmap = plt.get_cmap("coolwarm_r")
    probability_cmap = probability_cmap.copy() if hasattr(probability_cmap, "copy") else probability_cmap
    probability_cmap.set_bad(color="white")

    fig_prob, ax_prob = plt.subplots(figsize=(fig_size, fig_size))
    heatmap = ax_prob.imshow(probability_grid, cmap=probability_cmap, vmin=0, vmax=1, origin="lower")
    ax_prob.set_xticks(range(max_size))
    ax_prob.set_yticks(range(max_size))
    ax_prob.set_xticklabels(range(1, max_size + 1))
    ax_prob.set_yticklabels(range(1, max_size + 1))
    ax_prob.set_xlabel("Opponent pool size")
    ax_prob.set_ylabel("Our pool size")
    ax_prob.set_title(f"Win probability heatmap up to {max_size} objects")
    fig_prob.colorbar(heatmap, ax=ax_prob, label="Win probability (blue = better)")

    for i in range(max_size):
        for j in range(max_size):
            probability_value = probability_grid[i][j]
            text_color = "black"
            if not math.isnan(probability_value) and (probability_value < 0.25 or probability_value > 0.75):
                text_color = "white"
            ax_prob.text(j, i, format_probability(fraction_grid[i][j]), ha="center", va="center", color=text_color, fontsize=6)

    probability_filename = f"win_probability_heatmap_{scenario[0]}x{scenario[1]}.png"
    fig_prob.tight_layout()
    fig_prob.savefig(probability_filename, dpi=300)
    print(f"Saved win probability heatmap to {probability_filename}")

    bet_values = [value for row in bet_size_grid for value in row if value is not None]
    if bet_values:
        bet_min = min(bet_values)
        bet_max = max(bet_values)
        bet_data = [
            [float(value) if value is not None else math.nan for value in row]
            for row in bet_size_grid
        ]
        bet_cmap = plt.get_cmap("coolwarm_r")
        bet_cmap = bet_cmap.copy() if hasattr(bet_cmap, "copy") else bet_cmap
        bet_cmap.set_bad(color="white")

        fig_bet, ax_bet = plt.subplots(figsize=(fig_size, fig_size))
        bet_heatmap = ax_bet.imshow(
            bet_data,
            cmap=bet_cmap,
            vmin=bet_min,
            vmax=bet_max,
            origin="lower",
        )
        ax_bet.set_xticks(range(max_size))
        ax_bet.set_yticks(range(max_size))
        ax_bet.set_xticklabels(range(1, max_size + 1))
        ax_bet.set_yticklabels(range(1, max_size + 1))
        ax_bet.set_xlabel("Opponent pool size")
        ax_bet.set_ylabel("Our pool size")
        ax_bet.set_title(f"Optimal bet size heatmap up to {max_size} objects")
        fig_bet.colorbar(bet_heatmap, ax=ax_bet, label="Optimal bet size (blue = larger)")

        for i in range(max_size):
            for j in range(max_size):
                bet_value = bet_data[i][j]
                text_color = "black"
                if not math.isnan(bet_value) and (bet_value == bet_min or bet_value == bet_max):
                    text_color = "white"
                ax_bet.text(j, i, format_bet_size(bet_size_grid[i][j]), ha="center", va="center", color=text_color, fontsize=6)

        bet_filename = f"bet_size_heatmap_{scenario[0]}x{scenario[1]}.png"
        fig_bet.tight_layout()
        fig_bet.savefig(bet_filename, dpi=300)
        print(f"Saved bet size heatmap to {bet_filename}")
    else:
        print("No cached bet sizes available to visualize.")

    plt.show()

if __name__ == "__main__":
    scenario = (100, 100)
    best_bet = get_best_bet_size(scenario)
    p = prob_win(scenario, best_bet)
    print(f"Best chance of winning in scenario {scenario} is {p} (~{float(p):.2f}%) with bet size of {best_bet}")
    # see what the probability of winning is if you bet half your pool
    half_bet = scenario[0] // 2
    half_bet_prob = prob_win(scenario, half_bet)
    print(f"Probability of winning if you have a bet size of half your pool ({half_bet}) in scenario {scenario} is {half_bet_prob} (~{float(half_bet_prob):.2f}%)")
    print("Generating visualizations...")
    visualize_scenario(scenario)
    print("Visualizations generated and saved.")