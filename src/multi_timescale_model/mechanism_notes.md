## Notes on mechanisms and units

* For simple unimolecular reactions (e.g. [C] > [D]), the unit of k is s^-1
* For unimolecular light-driven reactions (e.g. [B] > [C]), phi is the dimenionless quantum efficiency. Multiplication with photon flux (hv, unit: photons cm^-2 s^-1) and the absorption cross section (sigma, unit: cm2), gives the corresponding k value, which is in the unit s^-1
* For simple biomolecular reactions (not present in current mechanism), the unit of k would be M^-1 s^-1 (if concentrations are in M)
* For bimolecular light-driven reactions (e.g. 2 [A-Mono] > [B] or [A-Mono] + [O2] > [X]), the following assumptions are made: 
    * The reaction proceeds via a fast pre-equilibrium and a rate limiting second step
    [A] + [B] <> [C] >(k2)> [D]
    * The equilibirum between [A], [B] and [C] is decribed by the equilibrium constant (unit of K: M^-1)
    K = [C] / ([A] [B]), which means [C] = K [A] [B]
    * The rate of formation of [D] is given by
    d[D]/dt = k2 [C]
    * Substituting the term for [C] gives
    d[D]/dt = k2 K [A] [B]
    * Since the unit of k2 is s^-1 and the unit for K is M^-1, the correct bimolecular overall rate constant is obtaiend (unit: M^-1 s^-1). Also, the second reaction order automativally assumed by pyKES is correct
    * k2 is again a function of unitless quantum efficiency phi, photon flux and absorption cross section
    * However, when phi is fitted to the data, the combined value of "phi K" is obtained. Thus, dividing the obtained value by K gives the actual quantum efficiency phi

--> If this reasoning is correct, no quantum efficiencies or k values should change when going from normalized to actual concentration units (e.g. uM)
    * Logic: higher uM concentrations of products are obtained since reactants are also in higher concentration units
    --> this is wrong for bimolecular reactions, since the used values for biomolecular light-driven reactions are the product k2 K, which is in the unit M^-1 s^-1, the equilibrium constant part needs to be corrected for the change of concentration unit
        --> solution: dividing bimolecular rate constants by the scaling factor (cancels out concentration conversion, since d[D]/dt (M s^-1) = k2 K (s^-1 M^-1) [A] (M) [B] (M), )

TWO_PHOTON_MECHANISM = [
    '[A-Mono] > [A-Mono-Trans], phi1 ; hv1, sigma1',   # Eq 1 
    '[A-Mono-Trans] > [A-Mono], k1',                   # Eq 8
    '[A-Mono] + [O2] > [X] , phi2 ; hv1, sigma1',      # Eq 9
    '2 [A-Mono] > [B] , phi3 ; hv1, sigma1',           # Eq 2 
    '[B] > 2 [A-Mono], k2',                            # Eq 3
    '[B] > [C] , phi4 ; hv1, sigma1',                  # Eq 4
    '[B] > [C] , phi5 ; hv2, sigma2',                  # Eq 5
    '[C] > [D] + [F] , k3',                            # Eq 6 
    '[D] > [F] + [O2] , k4'                            # Eq 7
]