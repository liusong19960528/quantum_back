"""Test script for main.py using test_target circuits.

This script tests the main optimize() function with various circuits
from the test_target directory.
"""

from qiskit import QuantumCircuit

# Import main after path is set
from .main import optimize


def test_bell_state():
    """Test 1: Simple Bell state."""
    print("=" * 80)
    print("  Test 1: Bell State")
    print("=" * 80)
    
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    
    print("\nInput circuit:")
    print(qc.draw(output='text'))
    print(f"  Qubits: {qc.num_qubits}")
    print(f"  Depth: {qc.depth()}")
    print(f"  Gates: {qc.count_ops()}")
    
    print("\nOptimizing...")
    qasm = optimize(qc, depth=5, max_iterations=100, verbose=True)
    
    print(f"\n✓ Success! QASM length: {len(qasm)} characters")
    
    # Save
    with open('/tmp/bell_optimized.qasm', 'w') as f:
        f.write(qasm)
    print(f"✓ Saved to: /tmp/bell_optimized.qasm")
    
    return qasm


def test_3qubit_circuit():
    """Test 2: 3-qubit circuit."""
    print("\n\n" + "=" * 80)
    print("  Test 2: 3-Qubit Circuit")
    print("=" * 80)
    
    qc = QuantumCircuit(3)
    qc.h([0, 1, 2])
    qc.cz(0, 1)
    qc.cz(1, 2)
    qc.rz(0.5, 0)
    
    print("\nInput circuit:")
    print(qc.draw(output='text'))
    print(f"  Qubits: {qc.num_qubits}")
    print(f"  Depth: {qc.depth()}")
    print(f"  Gates: {qc.count_ops()}")
    
    print("\nOptimizing...")
    qasm = optimize(qc, depth=10, max_iterations=200, verbose=False)
    
    print(f"\n✓ Success! QASM length: {len(qasm)} characters")
    
    # Save
    with open('/tmp/3qubit_optimized.qasm', 'w') as f:
        f.write(qasm)
    print(f"✓ Saved to: /tmp/3qubit_optimized.qasm")
    
    return qasm


def test_schr_circuit():
    """Test 3: Schrodinger evolution circuit from test_target."""
    print("\n\n" + "=" * 80)
    print("  Test 3: Schrodinger Evolution Circuit")
    print("=" * 80)
    
    try:
        from src.test_target.generate_schr import generate_schr_qc
        
        print("\nGenerating Schrodinger evolution circuit...")
        print("Parameters: nx=2, na=2, R=2, Nt=1")
        
        qc = generate_schr_qc(nx=2, na=2, R=2, Nt=1, dt=0.1, section='evolution')
        
        print(f"\nGenerated circuit:")
        print(f"  Qubits: {qc.num_qubits}")
        print(f"  Depth: {qc.depth()}")
        print(f"  Gates: {qc.count_ops()}")
        
        print("\nOptimizing...")
        qasm = optimize(qc, depth=15, max_iterations=300, target_loss=1e-3, verbose=True)
        
        print(f"\n✓ Success! QASM length: {len(qasm)} characters")
        
        # Save
        with open('/tmp/schr_optimized.qasm', 'w') as f:
            f.write(qasm)
        print(f"✓ Saved to: /tmp/schr_optimized.qasm")
        
        return qasm
        
    except ImportError as e:
        print(f"\n⚠ Skipped: Could not import test_target ({e})")
        return None
    except Exception as e:
        print(f"\n✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_nuclear_circuit():
    """Test 4: Nuclear reflection circuit from test_target."""
    print("\n\n" + "=" * 80)
    print("  Test 4: Nuclear Reflection Circuit")
    print("=" * 80)
    
    try:
        from src.test_target.nuclear import build_reflection_circuit
        from qiskit import transpile
        
        print("\nGenerating nuclear reflection circuit...")
        qc = build_reflection_circuit()
        
        print(f"\nOriginal circuit:")
        print(f"  Qubits: {qc.num_qubits}")
        print(f"  Depth: {qc.depth()}")
        print(f"  Gates: {qc.count_ops()}")
        
        # Transpile to standard basis
        print("\nTranspiling to basis [rz, rx, ry, cz]...")
        qc_transpiled = transpile(qc, basis_gates=['rz', 'rx', 'ry', 'cz'], optimization_level=3)
        
        print(f"\nTranspiled circuit:")
        print(f"  Qubits: {qc_transpiled.num_qubits}")
        print(f"  Depth: {qc_transpiled.depth()}")
        print(f"  Gates: {qc_transpiled.count_ops()}")
        
        print("\nOptimizing...")
        print("(This may take a while for 8-qubit circuit...)")
        qasm = optimize(qc_transpiled, depth=20, max_iterations=500, target_loss=1e-3, verbose=True)
        
        print(f"\n✓ Success! QASM length: {len(qasm)} characters")
        
        # Save
        with open('/tmp/nuclear_optimized.qasm', 'w') as f:
            f.write(qasm)
        print(f"✓ Saved to: /tmp/nuclear_optimized.qasm")
        
        return qasm
        
    except ImportError as e:
        print(f"\n⚠ Skipped: Could not import test_target ({e})")
        return None
    except Exception as e:
        print(f"\n✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("  MAIN FUNCTION TEST SUITE")
    print("=" * 80)
    print("\nTesting the main optimize() function with various circuits.")
    
    results = {}
    
    # Test 1: Bell state
    try:
        results['bell'] = test_bell_state()
    except Exception as e:
        print(f"\n✗ Test 1 failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 2: 3-qubit circuit
    try:
        results['3qubit'] = test_3qubit_circuit()
    except Exception as e:
        print(f"\n✗ Test 2 failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 3: Schrodinger circuit
    try:
        results['schr'] = test_schr_circuit()
    except Exception as e:
        print(f"\n✗ Test 3 failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 4: Nuclear circuit (optional, ask user)
    user_input = input("\n\nRun Test 4 (Nuclear circuit, 8 qubits)? This may take a while. (y/n): ")
    if user_input.lower() == 'y':
        try:
            results['nuclear'] = test_nuclear_circuit()
        except Exception as e:
            print(f"\n✗ Test 4 failed: {e}")
            import traceback
            traceback.print_exc()
    
    # Summary
    print("\n\n" + "=" * 80)
    print("  TEST SUMMARY")
    print("=" * 80)
    
    passed = len([r for r in results.values() if r is not None])
    total = len(results)
    
    print(f"\nTests passed: {passed}/{total}")
    
    for name, result in results.items():
        status = "✓ PASS" if result is not None else "✗ FAIL"
        print(f"  {name}: {status}")
    
    print("\n" + "=" * 80)
    print("  TESTING COMPLETE")
    print("=" * 80)
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠ {total - passed} test(s) failed")
    
    print("\nUsage:")
    print("  from main import optimize")
    print("  qasm = optimize(your_circuit)")
    print("\nOutput files saved to /tmp/")


if __name__ == "__main__":
    main()

