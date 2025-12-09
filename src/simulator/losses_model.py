# Loss model — Sprint2

def apply_loss(amplitude: float, loss_db: float) -> float:
    return amplitude * (10 ** (-loss_db / 20.0))

def combine_crosstalk(amplitudes):
    n = len(amplitudes)
    factor = 1.0 - 0.01 * (n-1)
    return [a * factor for a in amplitudes]
