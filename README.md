# 🩸 GeoBlood - Backend API & GIS Engine

This repository contains the backend source code and core logic for the **GeoBlood** project, developed for the IT1106 module.

This application is built with Python and FastAPI. It serves as the brain of the GeoBlood system, handling data processing, database management, and third-party integrations.

### Key Features
* **Geospatial (GIS) Matching:** Utilizes MongoDB's `$near` queries to calculate distances and find eligible blood donors within a specific radius of a hospital.
* **Automated SMS Alerts:** Integrated with the Twilio API to dispatch real-time emergency notifications to matched donors.
* **Role-Based Authentication:** Secure endpoints for both Donors and Hospital Administrators.

### Tech Stack
* **Language:** Python 3.x
* **Framework:** FastAPI
* **Database:** MongoDB (NoSQL with GeoJSON support)
* **Services:** Twilio SMS API
