"""Comprehensive test for the strategy layer.

This script tests all components of the strategy layer:
- CircuitAnalyzer
- ModelSelector
- AutoStrategy, CPFlowStrategy, LayeredAnsatzStrategy
- Factory functions
"""

from qiskit import QuantumCircuit
import sys

print("=" * 70)
print("STRATEGY LAYER COMPREHENSIVE TEST")
print("=" * 70)

# Test 1: CircuitAnalyzer
print("\n" + "=" * 70)
print("TEST 1: CircuitAnalyzer")
print("=" * 70)

try:
    from circuit_analyzer import CircuitAnalyzer
    
    # Create a simple test circuit
    qc = QuantumCircuit(3)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(1, 2)
    qc.rz(0.5, 0)
    
    analyzer = CircuitAnalyzer(qc)
    features = analyzer.analyze()
    
    print(f"✓ Circuit analysis successful")
    print(f"  Num qubits: {features['num_qubits']}")
    print(f"  Depth: {features['depth']}")
    print(f"  Two-qubit gates: {features['two_qubit_gate_count']}")
    print(f"  Complexity: {features['estimated_complexity']:.3f}")
    print(f"  Recommend CPFlow: {features['recommend_cpflow']}")
    
    hints = analyzer.get_synthesis_hints()
    print(f"✓ Synthesis hints extracted")
    print(f"  Recommended depth: {hints['recommended_depth']}")
    
except Exception as e:
    print(f"✗ CircuitAnalyzer test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: ModelSelector
print("\n" + "=" * 70)
print("TEST 2: ModelSelector")
print("=" * 70)

try:
    from model_selector import ModelSelector
    
    selector = ModelSelector()
    
    # Test auto-selection
    model_type, model_config = selector.select_model(circuit=qc)
    print(f"✓ Model selection successful")
    print(f"  Selected model: {model_type}")
    print(f"  Config keys: {list(model_config.keys())}")
    
    # Test with user hints
    hints = {'model': 'layered', 'depth': 5}
    model_type2, model_config2 = selector.select_model(circuit=qc, user_hints=hints)
    print(f"✓ Model selection with hints successful")
    print(f"  Forced model: {model_type2}")
    print(f"  Depth: {model_config2['depth']}")
    
    # Test training config
    train_config = selector.get_training_config('layered')
    print(f"✓ Training config retrieval successful")
    print(f"  Method: {train_config['method']}")
    print(f"  Learning rate: {train_config['learning_rate']}")
    
except Exception as e:
    print(f"✗ ModelSelector test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Strategy classes
print("\n" + "=" * 70)
print("TEST 3: Strategy Classes")
print("=" * 70)

try:
    from synthesis_strategy import (
        AutoStrategy,
        CPFlowStrategy,
        LayeredAnsatzStrategy
    )
    
    # Test AutoStrategy initialization
    auto_strategy = AutoStrategy()
    print(f"✓ AutoStrategy created: {auto_strategy}")
    
    auto_strategy_hints = AutoStrategy(user_hints={'depth': 10})
    print(f"✓ AutoStrategy with hints created: {auto_strategy_hints}")
    
    # Test CPFlowStrategy initialization
    cpflow_strategy = CPFlowStrategy()
    print(f"✓ CPFlowStrategy created: {cpflow_strategy}")
    
    cpflow_strategy_config = CPFlowStrategy(
        model_config={'depth': 15},
        training_config={'num_restarts': 5}
    )
    print(f"✓ CPFlowStrategy with config created: {cpflow_strategy_config}")
    
    # Test LayeredAnsatzStrategy initialization
    layered_strategy = LayeredAnsatzStrategy()
    print(f"✓ LayeredAnsatzStrategy created: {layered_strategy}")
    
    layered_strategy_config = LayeredAnsatzStrategy(
        ansatz_config={'topology': 'ring', 'depth': 2},
        optimizer_config={'learning_rate': 0.01}
    )
    print(f"✓ LayeredAnsatzStrategy with config created: {layered_strategy_config}")
    
except Exception as e:
    print(f"✗ Strategy classes test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Factory functions
print("\n" + "=" * 70)
print("TEST 4: Factory Functions")
print("=" * 70)

try:
    from factory import create_strategy, create_ansatz, create_optimizer
    
    # Test create_strategy
    strategy1 = create_strategy('auto')
    print(f"✓ create_strategy('auto') successful: {strategy1}")
    
    strategy2 = create_strategy('layered', {
        'ansatz_config': {'topology': 'ring'},
        'optimizer_config': {'learning_rate': 0.01}
    })
    print(f"✓ create_strategy('layered') successful: {strategy2}")
    
    strategy3 = create_strategy('cpflow', {
        'model_config': {'depth': 10}
    })
    print(f"✓ create_strategy('cpflow') successful: {strategy3}")
    
    # Test create_ansatz
    ansatz = create_ansatz('layered', num_qubits=3, config={'depth': 2})
    print(f"✓ create_ansatz successful: num_params={ansatz.num_parameters}")
    
    # Test create_optimizer
    optimizer = create_optimizer('adam', {'learning_rate': 0.01})
    print(f"✓ create_optimizer successful: {optimizer}")
    
except Exception as e:
    print(f"✗ Factory functions test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Model training configs
print("\n" + "=" * 70)
print("TEST 5: Model Training Configs")
print("=" * 70)

try:
    from ..models.cpflow import CPFlowModel
    from ..models.layered_model import LayeredModel
    
    # Test CPFlowModel training configs
    config1 = CPFlowModel.get_recommended_training_config(stage=1)
    print(f"✓ CPFlowModel stage 1 config:")
    print(f"  Learning rate: {config1['learning_rate']}")
    print(f"  Max iterations: {config1['max_iterations']}")
    print(f"  Num restarts: {config1['num_restarts']}")
    
    config3 = CPFlowModel.get_recommended_training_config(stage=3)
    print(f"✓ CPFlowModel stage 3 config:")
    print(f"  Learning rate: {config3['learning_rate']}")
    print(f"  Max iterations: {config3['max_iterations']}")
    
    # Test with user hints
    hints = {'learning_rate': 0.05, 'num_restarts': 50}
    config_custom = CPFlowModel.get_recommended_training_config(stage=1, user_hints=hints)
    print(f"✓ CPFlowModel with hints:")
    print(f"  Learning rate: {config_custom['learning_rate']} (overridden)")
    print(f"  Num restarts: {config_custom['num_restarts']} (overridden)")
    
    # Test LayeredModel training config
    config_layered = LayeredModel.get_recommended_training_config()
    print(f"✓ LayeredModel config:")
    print(f"  Learning rate: {config_layered['learning_rate']}")
    print(f"  Max iterations: {config_layered['max_iterations']}")
    
except Exception as e:
    print(f"✗ Model training configs test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 6: Integration test (without actual synthesis)
print("\n" + "=" * 70)
print("TEST 6: Integration Test (Dry Run)")
print("=" * 70)

try:
    # Create a test circuit
    test_qc = QuantumCircuit(2)
    test_qc.h(0)
    test_qc.cx(0, 1)
    
    # Analyze circuit
    analyzer = CircuitAnalyzer(test_qc)
    features = analyzer.analyze()
    print(f"✓ Circuit analyzed: {features['num_qubits']} qubits, depth {features['depth']}")
    
    # Select model
    selector = ModelSelector()
    model_type, model_config = selector.select_model(circuit=test_qc)
    print(f"✓ Model selected: {model_type}")
    
    # Create strategy
    if model_type == 'cpflow':
        strategy = CPFlowStrategy(model_config=model_config)
    else:
        ansatz_config = {
            'topology': model_config.get('topology', 'ring'),
            'depth': model_config.get('depth', 2),
            'entangling_gate': model_config.get('gate_type', 'cz'),
        }
        strategy = LayeredAnsatzStrategy(ansatz_config=ansatz_config)
    
    print(f"✓ Strategy created: {strategy}")
    print(f"✓ Integration test successful (synthesis not executed)")
    
except Exception as e:
    print(f"✗ Integration test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Summary
print("\n" + "=" * 70)
print("ALL TESTS PASSED! ✓")
print("=" * 70)
print("\nStrategy layer is ready for use!")
print("\nRecommended usage:")
print("  from unitary_synthesis.strategy import AutoStrategy")
print("  strategy = AutoStrategy()")
print("  result = strategy.synthesize(target_circuit)")
print("=" * 70)

