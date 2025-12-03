GameState = tuple[int, int]
GameStateAndBet = tuple[int, int, int]
BetSize = int
Probability = float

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
        return update_memo(1)
    if state[1] <= 1:
        return update_memo(0)
    
    # probability that opponent says "yes" = fraction of bet pool in remaining pool
    bet_yes_prob = bet_size / state[0]
    bet_no_prob = 1 - bet_yes_prob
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
    ans = bet_yes_prob * (1 - bet_yes_loss_prob) + bet_no_prob * (1 - bet_no_loss_prob)

    assert 0 <= ans <= 1, f"{ans=}"
    return update_memo(ans)

def get_best_bet_size(state):
    def update_memo(ans):
        state_memo[state] = ans
        return ans
    
    if state in state_memo:
        return state_memo[state]
    
    best_bet_size = None
    best_prob_win = -1
    for bet_size in range(1, state[0]):
        bet_prob_win = prob_win(state, bet_size)
        if bet_prob_win > best_prob_win:
            best_prob_win = bet_prob_win
            best_bet_size = bet_size
    return update_memo(best_bet_size)

if __name__ == "__main__":
    scenario = (20, 20)
    best_bet = get_best_bet_size(scenario)
    p = prob_win(scenario, best_bet)
    print(f"{state_memo=}")
    print(f"{state_bet_memo=}")
    print(f"Best chance of winning in scenario {scenario} is {p} with bet size of {best_bet}")
    print(f"{state_bet_memo[((20, 20), 10)]=}")
    

    

