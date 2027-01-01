# Euler explicite pour x' = a x, x(0) = 1 : valeur finale et erreur selon le nombre de pas.
# Écrit data/euler.csv.

a, T, x0 = -2.0, 1.0, 1.0

function euler(N)
    h = T / N
    x = x0
    for _ in 1:N
        x += h * a * x
    end
    return x
end

exact = x0 * exp(a * T)
data = joinpath(@__DIR__, "..", "..", "data", "euler.csv")
open(data, "w") do io
    println(io, "N,xN,erreur")
    for N in (10, 100, 1000, 10000)
        x = euler(N)
        println(io, N, ",", x, ",", exact - x)
    end
end
