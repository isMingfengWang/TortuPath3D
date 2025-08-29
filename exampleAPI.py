from tortupath3d import TortuosityCalculator

calc = TortuosityCalculator(verbose=True)
binary_image = calc.load_3d_binary_image('data.npy')
paths = calc.calculate_multiple_paths(binary_image, 'y', 50)
stats = calc.analyze_tortuosity(paths, 'y', binary_image)
print(f"Mean tortuosity: {stats['tortuosities']['mean']:.3f}")