"""Exact, finite forecast-to-decision calculations (Python standard library)."""
from fractions import Fraction as F
from statistics import mean


def choose(prediction, truth):
    """Return the chosen action, its cost, and its regret; examples have no ties."""
    assert len(prediction) == len(truth) and len(set(prediction)) == len(prediction)
    chosen = min(range(len(prediction)), key=prediction.__getitem__)
    return chosen + 1, truth[chosen], truth[chosen] - min(truth)


def squared_error(observed, predicted):
    return mean((F(a) - F(b))**2 for a, b in zip(observed, predicted, strict=True))


def two_routes():
    truth = (10, 11)
    records = []
    for name, predicted in (("A", (F(53, 5), F(52, 5))), ("B", (13, 14))):
        action, actual, regret = choose(predicted, truth)
        mse = squared_error(truth, predicted)
        records.append((mse, action, actual, regret))
        print(f"forecast {name}: mean squared error {mse}; route {action}, cost {actual}, regret {regret}")
    assert records == [(F(9,25),2,11,1),(9,1,10,0)]


def four_contexts():
    x = tuple(map(F, range(4)))
    first_cost = tuple(map(F, (0, 0, 0, 3)))
    second_cost = F(1, 2)
    xbar, cbar = mean(x), mean(first_cost)
    slope = sum((j-xbar)*(c-cbar) for j,c in zip(x,first_cost)) / sum((j-xbar)**2 for j in x)
    intercept = cbar - slope*xbar
    assert (intercept,slope) == (F(-3,5),F(9,10))
    output = []
    for name, a, b in (("least squares",intercept,slope),("alternative",F(-3,4),F(1,2))):
        first_pred = tuple(a + b*j for j in x)
        choices = [choose((p,second_cost),(c,second_cost)) for p,c in zip(first_pred,first_cost)]
        # Only coordinate 1 is fitted; the second is predicted without error.
        mse1 = squared_error(first_cost, first_pred)
        avg_regret = mean(F(regret) for _,_,regret in choices)
        print(f"{name}: first-coordinate MSE {mse1}; actions {[row[0] for row in choices]};"
              f" average regret {avg_regret}")
        output.append((mse1,avg_regret))
    assert output[0][0] < output[1][0] and [v[1] for v in output] == [F(1,8),0]


if __name__ == "__main__":
    two_routes()
    four_contexts()
