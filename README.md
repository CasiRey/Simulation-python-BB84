# BB84 quantum key distribution: a simple simulation

A Python simulation of **BB84**, the first quantum key distribution (QKD) protocol, proposed by Charles Bennett and Gilles Brassard in 1984.

It shows the key idea of QKD: **an eavesdropper cannot measure the photons without disturbing them**, so her presence shows up as errors in the shared key.

![Error rate as Eve intercepts more photons](bb84_error_rate.png)

## Results

With 10,000 photons:

| Scenario | Bits kept after sifting | Error rate |
| --- | --- | --- |
| No eavesdropper | 5,021 | 0.0 % |
| Eve intercepts every photon | 5,039 | 24.9 % |

On a short exchange, the errors are easy to spot by comparing the two sifted keys:

```
=== 60 photons, Eve intercepts every photon ===
Alice's key: 1 1 0 0 0 0 1 1 1 0 1 1 1 1 0 1 1 0 1 1 0 0 0 0 0 0 1 0 0
Bob's key:   1 1 0 1 1 1 1 1 1 0 1 0 0 1 0 1 0 0 1 0 0 0 0 0 0 0 1 0 0
Errors:            ^ ^ ^           ^ ^       ^     ^
-> 7 errors out of 29 bits (24%)
```

About half of the bits are kept, because Alice's and Bob's bases match half of the time. With an intercept-and-resend attack, the error rate matches the theoretical value: Eve picks the wrong basis half of the time, and Bob then reads the wrong bit half of the time, so 1/2 × 1/2 = **25 %**.

## How the protocol works

1. **Alice** picks a random bit (0 or 1) and a random basis (`+` or `x`) for each photon, and sends a photon polarised accordingly.
2. **Eve** (optional) intercepts a share of the photons, measures them in a random basis, and resends a photon matching what she read.
3. **Bob** measures each photon in a random basis.
4. **Sifting:** over a public channel, Alice and Bob compare their bases (never their bits) and keep only the bits where the bases match.
5. **Error check:** they compare the kept bits to estimate the error rate. Close to 0 %: the key is safe. Around 25 %: someone was listening.

The quantum behaviour is modelled by one rule in `measure()`: measuring in the photon's basis returns the encoded bit; measuring in the other basis returns a random bit and leaves the photon in the measured state.

## Run it

```bash
pip install -r requirements.txt
python bb84.py
```

The script prints an example table of the first photons, Alice's and Bob's keys side by side for a short exchange (errors marked with `^`), the results for 10,000 photons with and without Eve, and saves the chart to `bb84_error_rate.png`. The random seed is fixed, so results are reproducible.

## Limitations

- **Ideal channel:** no photon loss and no detector noise. Real QKD links have a few percent of errors even without an eavesdropper, so they use a tolerance threshold.
- **One attack only:** Eve uses the simple intercept-and-resend strategy.
- **No post-processing:** error correction and privacy amplification, which turn the sifted bits into the final secret key, are not implemented.

## References

- C. H. Bennett and G. Brassard, "[Quantum cryptography: Public key distribution and coin tossing](https://arxiv.org/abs/2003.06557)", 1984.
- V. Scarani et al., "[The security of practical quantum key distribution](https://doi.org/10.1103/RevModPhys.81.1301)", *Reviews of Modern Physics* 81, 1301 (2009).

Built for a quantum mechanics presentation at ESILV (2026).
