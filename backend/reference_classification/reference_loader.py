
import pandas as pd


REFERENCE_FOLDER = "data/cbc_dataset/"


def load_lab_hb_ranges():

    file_path = REFERENCE_FOLDER + "lab_printed_hb_reference_ranges.csv"

    df = pd.read_csv(file_path)

    return df


def load_benchmark_a():

    file_path = REFERENCE_FOLDER + "benchmark_reference_set_A.csv"

    df = pd.read_csv(file_path)

    return df


def load_benchmark_b():

    file_path = REFERENCE_FOLDER + "benchmark_reference_set_B_Haq2026.csv"

    df = pd.read_csv(file_path)

    return df


if __name__ == "__main__":

    hb_ranges = load_lab_hb_ranges()
    benchmark_a = load_benchmark_a()
    benchmark_b = load_benchmark_b()

    print("REFERENCE DATA LOADED SUCCESSFULLY")

    print("\nLab-specific Hb ranges:", hb_ranges.shape)
    print("Benchmark A:", benchmark_a.shape)
    print("Benchmark B:", benchmark_b.shape)

    print("\nBenchmark A columns:")
    print(benchmark_a.columns.tolist())

    print("\nBenchmark B columns:")
    print(benchmark_b.columns.tolist())
