import matplotlib.pyplot as plt
import pandas as pd


def plot_genre_distribution(genre_distribution: pd.DataFrame):
    genre_distribution.plot(
        kind="bar",
        x="genre",
        y="movie_count",
        legend=False,
    )

    plt.title("Movies per genre")
    plt.xlabel("Genre")
    plt.ylabel("Number of movies")
    plt.tight_layout()
    plt.show()
