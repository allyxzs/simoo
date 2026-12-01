//! Kernel Monte Carlo do SIMOO (modelo de eventos independentes).
//!
//! stdin:  `runs seed horizon n_events` e depois `n_events` linhas `probabilidade perda`
//! stdout: `media_perda p95_perda taxa_ruina`
use std::io::{self, Read};

struct XorShift(u64);

impl XorShift {
    fn next_f64(&mut self) -> f64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        (self.0.wrapping_mul(0x2545F4914F6CDD1D) >> 11) as f64 / (1u64 << 53) as f64
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).expect("falha ao ler stdin");
    let mut it = input.split_whitespace();
    let runs: usize = it.next().and_then(|x| x.parse().ok()).expect("runs");
    let seed: u64 = it.next().and_then(|x| x.parse().ok()).expect("seed");
    let horizon: usize = it.next().and_then(|x| x.parse().ok()).expect("horizon");
    let n: usize = it.next().and_then(|x| x.parse().ok()).expect("n_events");
    let events: Vec<(f64, f64)> = (0..n)
        .map(|_| {
            let p = it.next().and_then(|x| x.parse().ok()).expect("p");
            let l = it.next().and_then(|x| x.parse().ok()).expect("loss");
            (p, l)
        })
        .collect();

    let mut rng = XorShift(seed.wrapping_mul(0x9E3779B97F4A7C15) | 1);
    let mut losses: Vec<f64> = Vec::with_capacity(runs);
    for _ in 0..runs {
        let mut total = 0.0;
        for _ in 0..horizon {
            for &(p, loss) in &events {
                if rng.next_f64() < p {
                    total += loss;
                }
            }
        }
        losses.push(total);
    }
    losses.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let mean = losses.iter().sum::<f64>() / runs as f64;
    let p95 = losses[((runs - 1) as f64 * 0.95) as usize];
    let ruin = losses.iter().filter(|&&l| l >= 100.0).count() as f64 / runs as f64;
    println!("{mean} {p95} {ruin}");
}
