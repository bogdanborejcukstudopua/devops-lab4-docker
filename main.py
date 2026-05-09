# Модель: Математичне моделювання перехідних процесів в електричному ланцюзі (RLC)
# Автор: Борейчук Б.М., група АІ-235, варіант №5 (comfort)

import os
import numpy as np
from flask import Flask, jsonify
from scipy.integrate import odeint

app = Flask(__name__)

class TransientModel:
    def __init__(self, params_dict):
        self.R = params_dict['R']
        self.L = params_dict['L']
        self.C = params_dict['C']

    def system_equations(self, state, t, E_func):
        i, u_c = state
        E_val = E_func(t)
        didt = (E_val - self.R * i - u_c) / self.L
        ducdt = i / self.C
        return [didt, ducdt]

    def solve(self, t_span, initial_cond, E_func):
        return odeint(self.system_equations, initial_cond, t_span, args=(E_func,))

@app.route('/')
def run_experiment():
    student = os.getenv("STUDENT_NAME", "Борейчук Б.М.")
    group = os.getenv("GROUP", "АІ-235")
    mode = os.getenv("MODE", "comfort")

    if mode == "eco":
        params = {'R': 20.0, 'L': 0.5, 'C': 0.002}
    else: # comfort
        params = {'R': 10.0, 'L': 0.1, 'C': 0.001}

    model = TransientModel(params)
    
    t = np.linspace(0, 0.1, 50)
    initial_state = [0.0, 0.0]
    solution = model.solve(t, initial_state, lambda t: 100.0)

    final_current, final_voltage = solution[-1]

    return jsonify({
        "info": {
            "model": "Математичне моделювання перехідних процесів RLC",
            "student": student,
            "group": group,
            "mode": mode
        },
        "circuit_parameters": params,
        "results_at_t_0.1": {
            "current_i": round(final_current, 4),
            "voltage_uC": round(final_voltage, 4)
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

