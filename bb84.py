"""
BB84 quantum key distribution - a simple simulation.

Alice sends photons encoded in random bases, Bob measures them in random bases,
and they keep only the bits where their bases match. An eavesdropper (Eve) who
measures the photons on the way introduces errors that Alice and Bob can detect.

Run:  python bb84.py
"""

import numpy as np
import matplotlib.pyplot as plt

RNG = np.random.default_rng(seed=42)  # fixed seed so the results are reproducible

# Bases: 0 = "+" (horizontal / vertical), 1 = "x" (diagonal / anti-diagonal)
BASIS_SYMBOL = {0: "+", 1: "x"}


def measure(photon_bits, photon_bases, measure_bases):
    """Measure photons in the given bases.

    Right basis  -> you read the bit that was encoded.
    Wrong basis  -> the result is random (50 / 50), as quantum mechanics says.
    After the measurement, the photon is in the state that was read,
    in the basis that was used: the original state is lost.
    """
    same_basis = photon_bases == measure_bases
    random_bits = RNG.integers(0, 2, size=len(photon_bits))
    return np.where(same_basis, photon_bits, random_bits)


def run_bb84(n_photons, eve_fraction=0.0):
    """Run one BB84 exchange.

    eve_fraction = share of photons Eve intercepts (0 = no Eve, 1 = all of them).
    Returns the error rate measured on the kept bits, plus the details.
    """
    # 1. Alice picks a random bit and a random basis for each photon
    alice_bits = RNG.integers(0, 2, size=n_photons)
    alice_bases = RNG.integers(0, 2, size=n_photons)

    # The photon travelling on the fibre is described by (bit, basis)
    photon_bits, photon_bases = alice_bits.copy(), alice_bases.copy()

    # 2. (Optional) Eve intercepts some photons, measures them in a random
    #    basis and sends Bob a new photon matching what she read
    intercepted = RNG.random(n_photons) < eve_fraction
    eve_bases = RNG.integers(0, 2, size=n_photons)
    eve_results = measure(photon_bits, photon_bases, eve_bases)
    photon_bits = np.where(intercepted, eve_results, photon_bits)
    photon_bases = np.where(intercepted, eve_bases, photon_bases)

    # 3. Bob measures each photon in a random basis
    bob_bases = RNG.integers(0, 2, size=n_photons)
    bob_results = measure(photon_bits, photon_bases, bob_bases)

    # 4. Public discussion: compare bases, keep only the matching ones (sifting)
    kept = alice_bases == bob_bases
    alice_key, bob_key = alice_bits[kept], bob_results[kept]

    # 5. Error rate: share of kept bits where Alice and Bob disagree
    #    (in the real protocol they only compare a sacrificed sample)
    error_rate = np.mean(alice_key != bob_key)

    return {
        "error_rate": error_rate,
        "n_kept": int(kept.sum()),
        "alice_bits": alice_bits,
        "alice_bases": alice_bases,
        "bob_bases": bob_bases,
        "bob_results": bob_results,
        "kept": kept,
    }


def print_example(result, n_show=8):
    """Print the first photons as a table, like on the slide."""
    rows = [
        ("Alice's bit", [str(b) for b in result["alice_bits"][:n_show]]),
        ("Alice's basis", [BASIS_SYMBOL[b] for b in result["alice_bases"][:n_show]]),
        ("Bob's basis", [BASIS_SYMBOL[b] for b in result["bob_bases"][:n_show]]),
        ("Bob's result", [str(b) for b in result["bob_results"][:n_show]]),
        ("Kept?", ["yes" if k else "no" for k in result["kept"][:n_show]]),
    ]
    print("Photon".ljust(15) + "".join(str(i + 1).rjust(5) for i in range(n_show)))
    for name, values in rows:
        print(name.ljust(15) + "".join(v.rjust(5) for v in values))


def print_key_comparison(result, title):
    """Show Alice's and Bob's sifted keys side by side, with errors marked by ^."""
    alice_key = result["alice_bits"][result["kept"]]
    bob_key = result["bob_results"][result["kept"]]
    errors = alice_key != bob_key
    print(f"\n=== {title} ===")
    print("Alice's key: " + " ".join(str(b) for b in alice_key))
    print("Bob's key:   " + " ".join(str(b) for b in bob_key))
    print("Errors:      " + " ".join("^" if e else " " for e in errors))
    print(f"-> {errors.sum()} errors out of {len(alice_key)} bits "
          f"({errors.mean():.0%})")


def plot_error_rate(n_photons=20_000, filename="bb84_error_rate.png"):
    """Error rate as Eve intercepts more and more photons."""
    fractions = np.linspace(0, 1, 11)
    simulated = [run_bb84(n_photons, f)["error_rate"] * 100 for f in fractions]
    theory = fractions * 25  # each intercepted photon gives 1/2 x 1/2 = 25 % errors

    blue, ink, quiet, grid = "#257de0", "#191919", "#666666", "#e7e7e7"
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=200)
    ax.plot(fractions * 100, theory, color=quiet, linewidth=1.5, linestyle="--",
            label="Theory: 25 % x share intercepted")
    ax.plot(fractions * 100, simulated, color=blue, linewidth=2, marker="o",
            markersize=6, markeredgecolor="white", markeredgewidth=1.5,
            label=f"Simulation ({n_photons:,} photons per run)")

    arrow = dict(arrowstyle="-", color=quiet, linewidth=0.8)
    ax.annotate(f"{simulated[0]:.1f} % without Eve", (0, simulated[0]),
                xytext=(18, 1.5), color=ink, fontsize=10, arrowprops=arrow)
    ax.annotate(f"{simulated[-1]:.1f} % when Eve\nintercepts every photon",
                (100, simulated[-1]), xytext=(97, 9), ha="right", color=ink,
                fontsize=10, arrowprops=arrow)

    ax.set_title("The more Eve listens, the more errors Bob sees",
                 loc="left", fontsize=13, fontweight="bold", color=ink)
    ax.set_xlabel("Share of photons intercepted by Eve (%)", color=quiet)
    ax.set_ylabel("Error rate on the kept bits (%)", color=quiet)
    ax.set_xlim(-3, 103)
    ax.set_ylim(0, 30)
    ax.grid(axis="y", color=grid, linewidth=0.8)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(quiet)
    ax.tick_params(colors=quiet, length=0)
    ax.legend(frameon=False, loc="upper left", labelcolor=quiet, fontsize=9)
    fig.tight_layout()
    fig.savefig(filename)
    print(f"\nChart saved to {filename}")


if __name__ == "__main__":
    print("=== Example: first 12 photons, no eavesdropper ===")
    example = run_bb84(12)
    print_example(example, n_show=12)
    key = example["alice_bits"][example["kept"]]
    print("Shared key:", " ".join(str(b) for b in key))

    # Same short exchange, without then with Eve: compare the two sifted keys
    print_key_comparison(run_bb84(60, eve_fraction=0.0), "60 photons, no Eve")
    print_key_comparison(run_bb84(60, eve_fraction=1.0),
                         "60 photons, Eve intercepts every photon")

    n = 10_000
    no_eve = run_bb84(n, eve_fraction=0.0)
    with_eve = run_bb84(n, eve_fraction=1.0)
    print(f"\n=== {n:,} photons ===")
    print(f"Without Eve: {no_eve['n_kept']:,} bits kept, "
          f"error rate = {no_eve['error_rate']:.1%}")
    print(f"With Eve   : {with_eve['n_kept']:,} bits kept, "
          f"error rate = {with_eve['error_rate']:.1%}")

    plot_error_rate()
