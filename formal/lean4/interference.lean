namespace LuxCompute

structure Phasor where
  re : Float
  im : Float

def magnitude (p : Phasor) : Float := Float.sqrt (p.re*p.re + p.im*p.im)

def from_amp_phase (A phi : Float) : Phasor := ⟨A * Float.cos phi, A * Float.sin phi⟩

def add (p q : Phasor) : Phasor := ⟨p.re + q.re, p.im + q.im⟩

theorem add_magnitude_leq_sum (p q : Phasor) : magnitude (add p q) <= magnitude p + magnitude q := by
  admit

end LuxCompute
