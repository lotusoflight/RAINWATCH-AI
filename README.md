# RAINWATCH AI



AI/ML Based Integrated Heavy Rainfall Early Warning and Inundation Prediction System Using Satellite Data.



## Project Overview



RAINWATCH AI is a Django-based prototype designed to analyse rainfall data, estimate rainfall trends, classify flood risk levels, and generate threshold-based heavy rainfall alerts.



## Features



- User registration and authentication using JWT.

- Rainfall data management and REST APIs.

- NASA GPM IMERG satellite rainfall data visualization.

- Rainfall prediction experiments using Linear Regression and Random Forest.

- Rule-based flood-risk classification.

- Threshold-based rainfall alerts.

- Dashboard for rainfall and alert information.



## Technology Stack



- Python

- Django

- Django REST Framework

- MySQL (local development)

- PostgreSQL (deployment configuration)

- Pandas, NumPy and Scikit-learn

- HTML, CSS and JavaScript



## Data Sources



- NASA GPM IMERG V07 satellite precipitation data.

- Historical rainfall dataset obtained from NWIC.



## Important Limitations



This is an academic prototype. The rainfall prediction models have not demonstrated better performance than the mean baseline in the current evaluation.



Flood-risk categories and estimated inundation depths are illustrative rule-based outputs. They are not scientifically validated flood forecasts or official government warnings.



The system does not currently provide operational real-time satellite monitoring or official emergency alerts.



## Local Setup



1. Clone this repository.

2. Create and activate a Python virtual environment.

3. Install dependencies:



  `pip install -r requirements.txt`



4. Create a `.env` file using `.env.example` as a reference.

5. Configure your database and environment variables.

6. Run migrations:



  `python manage.py migrate`



7. Start the development server:



  `python manage.py runserver`



## Environment Variables



Refer to `backend/.env.example` for the required environment variable names.



Never commit real passwords, secret keys, or database credentials.



## Project Status



Academic project prototype - under development.

