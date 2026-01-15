import numpy as np

def test_joint_entropy(joint_entropy, return_logical = False):
    p_xy = np.array([
        [1/8, 1/16, 1/32, 1/32],
        [1/16, 1/8, 1/32, 1/32],
        [1/16, 1/16, 1/16, 1/16],
        [1/4, 0, 0, 0]
    ])
    expected_entropy = 3.375
    result = joint_entropy(p_xy)
    
    assert isinstance(result, float), f"Expected float, got {type(result)}"
    assert np.isclose(result, expected_entropy), f"Expected {expected_entropy}, got {result}"
    
    if return_logical:
        return True
    
    print("Test passed")
    
def test_marginal_distribution(marginal_distribution, return_logical = False):
    p_xy = np.array([
        [1/8, 1/16, 1/32, 1/32],
        [1/16, 1/8, 1/32, 1/32],
        [1/16, 1/16, 1/16, 1/16],
        [1/4, 0, 0, 0]
    ])
    expected_p_x = [0.5, 0.25, 0.125, 0.125]
    result = marginal_distribution(p_xy, axis=0)
    
    assert isinstance(result, np.ndarray), f"Expected np.ndarray, got {type(result)}"
    assert np.allclose(result, expected_p_x), f"Expected {expected_p_x}, got {result}"
    
    if return_logical:
        return True
    
    print("Test passed")

def test_marginal_entropy(marginal_entropy, return_logical = False):
    p_x = np.array([0.5, 0.25, 0.125, 0.125])
    expected_entropy = 1.75
    result = marginal_entropy(p_x)
    
    assert isinstance(result, float), f"Expected float, got {type(result)}"
    assert np.isclose(result, expected_entropy), f"Expected {expected_entropy}, got {result}"
    
    if return_logical:
        return True
    
    print("Test passed")

def test_conditional_entropy(conditional_entropy, return_logical = False):
    p_xy = np.array([
        [1/8, 1/16, 1/32, 1/32],
        [1/16, 1/8, 1/32, 1/32],
        [1/16, 1/16, 1/16, 1/16],
        [1/4, 0, 0, 0]
    ])
    p_y = np.array([0.25, 0.25, 0.25, 0.25])
    expected_H_X_given_Y = [1.75, 1.75, 2.0, 0.0]
    result = conditional_entropy(p_xy, p_y)
    
    assert isinstance(result, list), f"Expected list, got {type(result)}"
    assert np.allclose(result, expected_H_X_given_Y), f"Expected {expected_H_X_given_Y}, got {result}"
    
    if return_logical:
        return True
    
    print("Test passed")

def test_mutual_information(mutual_information, return_logical = False):
    H_X = 1.75
    H_Y = 2
    H_XY = 3.375
    expected_I_XY = 0.375
    result = mutual_information(H_X, H_Y, H_XY)
    
    assert isinstance(result, float), f"Expected float, got {type(result)}"
    assert np.isclose(result, expected_I_XY), f"Expected {expected_I_XY}, got {result}"
    
    if return_logical:
        return True
    
    print("Test passed")

def test_normalized_mutual_information(normalized_mutual_information, return_logical = False):
    I_XY = 0.375
    H_X = 1.75
    H_Y = 2
    expected_nmi = 0.214285
    result = normalized_mutual_information(I_XY, H_X, H_Y)
    
    assert isinstance(result, float), f"Expected float, got {type(result)}"
    assert np.isclose(result, expected_nmi), f"Expected {expected_nmi}, got {result}"
    
    if return_logical:
        return True
    
    print("Test passed")

# Run all tests and return a score based on the number of successful tests
def run_tests(joint_entropy, marginal_distribution, marginal_entropy, conditional_entropy, mutual_information, normalized_mutual_information):
    score = 0
    score += test_joint_entropy(joint_entropy, True)
    score += test_marginal_distribution(marginal_distribution, True)
    score += test_marginal_entropy(marginal_entropy, True)
    score += test_conditional_entropy(conditional_entropy, True)
    score += test_mutual_information(mutual_information, True)
    score += test_normalized_mutual_information(normalized_mutual_information, True)
    
    print(f"Total tests passed: {score} / 6 -> {round(score/6*100, 2)}%")
