# Movie Data Project

<!--toc:start-->
- [Movie Data Project](#movie-data-project)
  - [Setup](#setup)
  - [Usage](#usage)
    - [Ingest](#ingest)
    - [Enrich](#enrich)
    - [Analytics](#analytics)
<!--toc:end-->

## Setup

- Requires a csv in the following format:

```csv
Watched?,Title,Year,Genre,Suggested by
FALSE,10 to Midnight,1983,"Crime, Drama, Thriller",Felix
FALSE,28 Days Later,2002,"Horror, Sci-Fi, Thriller",Felix
FALSE,28 Weeks Later,2007,"Horror, Sci-Fi",Felix
FALSE,28 Years Later,2025,"Horror, Thriller",Felix
FALSE,28 Years Later: The Bone Temple,2026,"Horror, Sci-Fi",Felix
FALSE,A Beautiful Mind,2001,"Biography, Drama",Jannes
FALSE,A Boy and His Dog,1975,"Comedy, Drama, Sci-Fi",Felix
FALSE,A Bridge Too Far,1977,"Drama, History, War",Jannes
```

- Create a `conda` environment by running: `conda create --file environment.yml`
- You will need an [OMDb](https://www.omdbapi.com/) API key to query for additional movie data
  - this has to be passed as an environment variable. You can create an `.env` like:

    ```
    API_KEY=<your_key>
    ```

## Usage

Be sure to activate the conda env, e.g. by running: `conda activate movie-analytics`

### Ingest

Ingest your watchlist csv by running:

```python
python src/ingest.py --in data/raw/movies.csv --dest data/processed/watchlist.parquet
```

### Enrich

Enrich movie data with additional data from the OMDb API by running:

```python
python src/enrich.py --in data/processed/watchlist.parquet
```

### Analytics

TODO: this is not yet implemented
