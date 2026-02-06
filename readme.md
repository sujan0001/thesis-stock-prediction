as i am running the python in virtual environment.
All experiments were conducted in an isolated Python virtual environment
to ensure reproducibility.
cd ~/Desktop/thesis_model
source venv/bin/activate

http://localhost:8000/ui/index.html
python -m http.server 8000
python scripts/train_models.py
python verify_data.py
python clean_data.py



considerations

the data learning phase
i cna see that in the original data the %change was 0 in the early days of the stock.
people in the past did not use to dabble in stocks.

stocks price is fundamentally determined by the demand and supply of the stock.
so people not dabbling into stocks meant that the demand was not high.
so if machine learns the patterns of early/starting days of the stocks then it might not be able to predict the modern day patterns.
