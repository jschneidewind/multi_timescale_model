"""
Reaction mechanisms for kinetic modeling.
"""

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

TWO_PHOTON_MECHANISM_WITH_EXCITED_STATES = [
    '[A-Mono] > [A-Mono-excited], k1 ; hv_functionA',
    '[A-Mono-excited] > [A-Mono], k2',
    '[A-Mono-excited] > [A-Mono-Trans], k3',
    '[A-Mono-excited] + [O2] > [X] , k4',
    '[A-Mono-excited] + [A-Mono] > [B] , k5',
    '[B] > 2 [A-Mono], k6',
    '[B] > [B-excited], k1 ; hv_functionB',
    '[B-excited] > [B], k7',
    '[B-excited] > [C] , k8',
    '[C] > [D] + [F] , k9',
    '[D] > [F] + [O2] , k10',
    '[A-Mono-Trans] > [A-Mono], k11'
]

TWO_PHOTON_MECHANISM_WITH_EXCITED_STATES_NO_HV_FUNCTIONS = [
    '[A-Mono] > [A-Mono-excited], k1 ; hv1, sigma1',
    '[A-Mono-excited] > [A-Mono], k2',
    '[A-Mono-excited] > [A-Mono-Trans], k3',
    '[A-Mono-excited] + [O2] > [X] , k4',
    '[A-Mono-excited] + [A-Mono] > [B] , k5',
    '[B] > 2 [A-Mono], k6',
    '[B] > [B-excited], k1 ; hv1, sigma1',
    '[B-excited] > [B], k7',
    '[B-excited] > [C] , k8',
    '[C] > [D] + [F] , k9',
    '[D] > [F] + [O2] , k10',
    '[A-Mono-Trans] > [A-Mono], k11'
]
