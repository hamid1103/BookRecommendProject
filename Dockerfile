FROM python:3
LABEL authors="corvo"

WORKDIR /usr/src/app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
RUN python -m spacy download nl_core_news_sm

COPY ./model ./model
COPY ./OriginalDatasets ./OriginalDatasets
COPY ./preprocessing.py ./preprocessing.py
COPY ./main.py ./main.py

CMD [ "python", "./main.py" ]