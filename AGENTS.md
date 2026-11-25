# Project: Materials Informatics Bayesian Optimization
Python: conda env mi only; never install outside it.
Data: raw in data/raw/; API keys only in .env.
Labels stay hidden; reveal one only through a query.
Budget, seeds, starting points in config.yaml.
Each step: print row counts + one sanity check.
Never generate synthetic data as a fallback.
Ask before deleting files.
