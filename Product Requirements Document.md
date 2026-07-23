# **Product Requirements Document (PRD)**

**Project Name:** Predictive Analytics Dashboard for Regional Flood Forecasting

**Case Study:** Borno State, Nigeria

**Document Version:** 1.0

**Target Audience:** Development Team, Project Supervisor, Stakeholders (NEMA, SEMA)

## **1\. Executive Summary**

The project aims to develop a web-based predictive analytics dashboard that utilizes historical meteorological data and machine learning to forecast flood risks in Borno State, Nigeria. Currently, flood management in the region is largely reactive. This product will shift the paradigm towards proactive disaster management by translating complex weather data and predictive models into actionable, easy-to-understand visual insights for local authorities and disaster management agencies.

## **2\. Problem Statement**

Borno State experiences recurring, destructive flooding (e.g., the 2022 floods displacing \>100,000 residents) due to excessive rainfall and river overflow. Local authorities lack access to localized, data-driven early warning systems. Existing meteorological data from agencies like NiMet is underutilized at the local decision-making level due to the absence of accessible predictive and visualization tools.

## **3\. User Personas**

* **Disaster Management Official (e.g., SEMA/NEMA Agent):** Needs to know the probability of flooding in the upcoming week to mobilize resources and plan evacuations. Not a data scientist; requires clear risk indicators.  
* **Local Government Chairman/Community Leader:** Needs high-level, easy-to-read warnings (e.g., "High Risk", "Moderate Risk") to alert constituents and activate community response plans.  
* **Environmental Analyst/Hydrologist:** Needs to view historical trends, cumulative rainfall data, and model outputs to inform long-term environmental planning.

## **4\. Product Objectives & Success Metrics**

* **Objective 1:** Accurately predict flood events based on multi-day weather patterns.  
  * *Metric:* ML Model achieves an accuracy of \>85% and an AUC-ROC of \>0.90 (Targeting 89.3% and 0.94 via Gradient Boosting).  
* **Objective 2:** Provide a highly usable interface for non-technical users.  
  * *Metric:* Achieve a System Usability Scale (SUS) score of \>68 (Targeting \>78.5).  
* **Objective 3:** Ensure rapid access to insights.  
  * *Metric:* Dashboard page load and rendering time \< 1.5 seconds.

## **5\. Functional Requirements**

### **5.1 Data Processing & Machine Learning Engine**

* **F1.1 Data Ingestion:** The system must connect to a MySQL database containing at least 10 years of preprocessed historical weather data (2013-2023).  
* **F1.2 Feature Engineering:** The backend must automatically compute derived variables required by the model, notably:  
  * Cumulative 7-day rainfall.  
  * Lagged 14-day rainfall.  
  * Monthly rainfall anomalies.  
  * Binary seasonal indicators (Wet/Dry).  
* **F1.3 Predictive Modeling:** The system will utilize a trained Gradient Boosting classifier to calculate the probability of a flood event (Class 1\) vs. no flood (Class 0\) based on the input features.

### **5.2 Frontend Dashboard Features**

The UI must follow Tufte’s principle of maximizing the data-to-ink ratio (minimal visual clutter).

* **F2.1 Overview Panel:**  
  * Display the current aggregate Flood Risk Level (Low, Moderate, High).  
  * Display key current meteorological indicators (latest recorded temperature, humidity, rainfall).  
* **F2.2 Rainfall Trend Visualization:**  
  * Interactive line chart displaying daily and cumulative rainfall.  
  * Time window selector: Users can toggle between 30-day, 90-day, and 365-day views.  
  * Include a horizontal reference line indicating historical monthly averages.  
  * *Crucial UX Note:* The time-window selector must be prominently labeled to prevent user confusion.  
* **F2.3 Flood Probability Forecast (7-Day):**  
  * Bar chart showing the percentage probability of flooding for the next 7 days.  
  * *Traffic-light color coding:*  
    * Green: \< 30% probability  
    * Amber: 30% \- 60% probability  
    * Red: \> 60% probability  
* **F2.4 Historical Flood Incident Log:**  
  * A searchable/scrollable chronological data table.  
  * Columns: Date, Affected Local Government Area (LGA), Estimated Displaced Persons, Preceding Rainfall Level.  
* **F2.5 Tooltips & Contextual Help:**  
  * Hover-over tooltips on all charts to show exact data values.  
  * Brief explanatory text/tooltips for technical indicators to aid non-technical users.

## **6\. Non-Functional Requirements**

* **NFR1 Performance:** The application must load within 1.4 seconds on average over a standard broadband connection. Chart rendering must be smooth and lag-free.  
* **NFR2 Responsiveness:** The dashboard must be fully responsive, functioning correctly on desktop, tablet, and mobile browsers (essential for field agents).  
* **NFR3 Tech Stack Restrictions:**  
  * *Backend:* Python (Flask).  
  * *Machine Learning:* Scikit-learn, Pandas, NumPy.  
  * *Database:* MySQL.  
  * *Frontend:* HTML5, CSS3, JavaScript.  
  * *Visualization:* Chart.js (client-side rendering, no plugins required).  
* **NFR4 Architecture:** Strict adherence to a 3-tier architecture (Data Layer, Processing/Analytics Layer, Presentation Layer).

## **7\. Data Requirements**

* **Variables Needed:** Daily rainfall (mm), Maximum temperature (°C), Minimum temperature (°C), Relative humidity (%), Wind speed (km/h).  
* **Primary Sources:** NiMet, NEMA, NIHSA, NOAA Global Historical Climatology Network.  
* **Preprocessing Rules:** Linear interpolation for missing gaps up to 5 days; mean imputation for isolated gaps. Retain verified extreme outliers (do not delete valid storm data).

## **8\. Out of Scope (Future Iterations)**

* Real-time satellite data integration (e.g., TRMM, GPM).  
* Deep learning models (e.g., LSTM networks).  
* GIS-based spatial mapping (Leaflet.js/Google Maps integration).  
* Automated SMS/Email alert dispatching.