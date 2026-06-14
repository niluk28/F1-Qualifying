# F1 Qualifying Take-Home Exercise

# Overview
This repository contains a Python console application for the Audi F1 software exercise. It reads the Australian Grand Prix qualifying lap times dataset from a local JSON file, prompts for a driver code, and shows:

- the driver's best valid lap in Q1, Q2, and Q3
- the driver's final classified qualifying position

# Language and Tools
I chose Python because the task is mainly data parsing, validation, and ranking logic. It let me keep the solution simple and runnable with minimal setup. It was also the preferred language for this exercise.

# Requirements
- Python 3.10+
- pytest for running automated tests

# Running the Application
1. Open integrated terminal in the f1_qualifying folder

2. Get the dataset run this in terminal:
mac:
curl -L "https://raw.githubusercontent.com/TracingInsights/2026/main/Australian%20Grand%20Prix/Qualifying/session_laptimes.json" -o session_laptimes.json

windows:
curl.exe -L "https://raw.githubusercontent.com/TracingInsights/2026/main/Australian%20Grand%20Prix/Qualifying/session_laptimes.json" -o session_laptimes.json

3. To run on console run this in terminal:
python3 qualifying.py

# Running Tests
1. Open integrated terminal in the f1_qualifying folder

2. Download pytest, run this in terminal:
mac:
python3 -m pip install pytest

windows:
python -m pip install pytest

3. To run the test, run this in terminal:
python3 -m pytest -q test.py

# Approach and Architecture
The application is structured as a single Python module with no external dependencies apart from pytest for testing. I split the code into four layers, loading and validating the file, transforming the data, applying the domain logic, and presenting the output to the user. The first thing the code does after loading the file is convert the data from its column format, where each field was a single long list, into row of records which was one dictionary per lap. This makes all the filtering much more readable and less error prone. To decide whether a lap counts, I used the pb field in the dataset. I assumed if pb is true it means that lap was the driver's fastest valid effort, the dataset has already worked this out for us. This was simpler and more reliable than trying to manually interpret the track status codes, which would have required understanding what different combinations of codes mean and writing extra logic to handle them. Qualifying position is derived by grouping drivers into the furthest session they reached and ranking within each group, rather than relying on the pos field which is always null in qualifying data. The interactive loop computes all positions once on startup so the data only needs to be processed once regardless of how many drivers the user queries.

# Assumptions and Trade-offs
I assumed the dataset follows standard F1 qualifying rules, with three sessions and drivers being eliminated after each one. I also chose to use the pb field, together with the deletion flag and lap time, to identify the best valid lap for each driver in a session rather than deriving that manually from every lap record. This kept the logic simpler and more robust within the time available. One trade-off I made was choosing a console app over a web or desktop app. That keeps the focus on the data processing logic rather than UI work, and means it can be run immediately with minimal setup. I also chose not to use external libraries such as pandas, since the dataset is small enough for Python’s built in tools and avoiding extra dependencies, it keeps the solution lightweight. Another trade-off was keeping the implementation mostly in a single file rather than splitting it into multiple modules. For a task of this size that keeps the code easy to follow, though for a larger project I would separate loading, domain logic, and presentation more clearly.

# Dataset
This solution uses the Australian Grand Prix qualifying lap times dataset from the Tracing Insights 2026 repository.

The dataset is not included in this repository. From inside the f1_qualifying directory, download session_laptimes.json

# AI Usage
I used AI assistance as a support tool while working through the exercise, mainly to check syntax, review error handling, help debug failing tests, and in the ranking logic when some of the rankings were incorrect. I reviewed the resulting code and understood the changes before using them.