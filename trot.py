import numpy as np
import matplotlib.pyplot as plt
import os
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, SparsePauliOp

def build_trotter_circuit(B, N, M, t):
    """
    Constructs a Trotterized circuit for Transverse Field Ising Model.
    H = sum(Z_i Z_{i+1}) + B * sum(X_i)
    """
    qc = QuantumCircuit(N)
    
    if M == 0: return qc 
    delta_t = t / M
    
    #Pre-calculate rotation angles
    #Evolution e^{-iHt}. 
    angle_x = 2 * B * delta_t
    angle_zz = 2 * delta_t

    for step in range(M):
        for j in range(N):
            qc.rx(angle_x, j)
            
        for j in range(N - 1):
            qc.rzz(angle_zz, j, j + 1)
            
        if step < M - 1:
            qc.barrier()
            
    return qc

#Setup Paths
script_dir = os.path.dirname(os.path.abspath(__file__))

#Save the Circuit Diagram (Static)
N_in = 6
M_in = 5
B_in = 0.4
t_in = 2.0

print("Generating Circuit Diagram...")
qc_demo = build_trotter_circuit(N=N_in, M=M_in, B=B_in, t=t_in)
circuit_path = os.path.join(script_dir, "circuit_diagram.png")
fig = qc_demo.draw(output='mpl', style='iqp')
fig.savefig(circuit_path, dpi=300)
print(f"Circuit saved to: {circuit_path}")

print("Simulating Time Evolution...")

#Simulation parameters
times = np.linspace(0, 3.0, 30)  
magnetization = []
dt_fixed = 0.1 

for t_val in times:
    if t_val == 0:
        magnetization.append(1.0)
        continue
        
    #M = t / dt
    steps = max(1, int(t_val / dt_fixed))
    
    #Build circuit for this specific time
    qc = build_trotter_circuit(N=N_in, M=steps, B=B_in, t=t_val)
    
    #Simulate State
    state = Statevector.from_instruction(qc)
    
    #Measure Average Magnetization <Z>
    #We sum <Z_i> for all qubits and divide by N
    total_Z = 0
    for i in range(N_in):
        #Create operator Z on qubit i (Identity elsewhere)
        #Note: Qiskit string order is reversed, but symmetric for Z avg
        op_str = "I" * i + "Z" + "I" * (N_in - 1 - i)
        op = SparsePauliOp.from_list([(op_str, 1)])
        total_Z += state.expectation_value(op).real
        
    magnetization.append(total_Z / N_in)

#Plot and Save Results
plt.figure(figsize=(10, 6))
plt.plot(times, magnetization, 'o-', color='darkorange', linewidth=2, markersize=6)

#Aesthetics with matplotlib
plt.title(f"Trotterized Time Evolution (Transverse Field B={B_in})", fontsize=14)
plt.xlabel("Time (t)", fontsize=12)
plt.ylabel("Average Magnetization <M_z>", fontsize=12)
plt.grid(True, linestyle='--', alpha=0.7)
plt.axhline(0, color='black', linewidth=1, alpha=0.5) # Zero line

#Save Graph
graph_path = os.path.join(script_dir, "time_evolution.png")
plt.savefig(graph_path, dpi=300)
print(f"Graph saved to: {graph_path}")
plt.show()
