🛍️ Smart Sack – Intelligent Ration Sack Monitoring System

<img width="1536" height="1024" alt="17822879592527906215668973791622" src="https://github.com/user-attachments/assets/94b5db7e-288a-48c3-a7da-921c25b39472" />

Smart Sack is an IoT-based monitoring and management system designed for ration shops and grain warehouses in India. The project aims to improve the way food grain sacks are stored, tracked, and distributed by combining real-time monitoring, spoilage-risk analysis, tamper detection, and stock visibility into one smart platform.
Instead of relying entirely on manual stock checks, Smart Sack gives both retailers and customers better transparency into grain availability, sack condition, and distribution flow.

📌 Project Overview
India’s ration distribution system handles huge volumes of essential food grains such as rice, wheat, and maize, but a large part of the process still depends on manual stock handling and limited visibility into sack condition. This can lead to issues such as:
*inaccurate stock awareness
*spoilage due to poor storage conditions
*difficulty in identifying damaged or *tampered sacks
*delays in distribution
*lack of transparency for beneficiaries

Smart Sack was developed to solve this problem by turning ordinary grain sacks into trackable smart units. Each sack is monitored using IoT-based sensing and data logging so that important parameters like quantity, moisture level, spoilage risk, and tamper status can be tracked in real time. The system was designed not only for warehouse and ration-shop operators, but also to improve visibility for customers receiving ration supplies.

🎯 Why We Built Smart Sack
We chose Smart Sack because ration shops are a critical part of India’s public distribution system, yet stock monitoring is often still done manually. That makes it difficult to quickly identify:

*when a sack is nearing depletion
*whether moisture is affecting grain quality
*whether a sack has been tampered with or mishandled
*how much stock is actually available across multiple locations

Our goal was to build a system that makes ration stock handling more transparent, efficient, and reliable. Instead of checking sacks one by one, retailers could use Smart Sack to monitor their inventory digitally, while customers could also get visibility into ration availability and distribution status.

👥 Customer and Retailer Perspective
1. Customer Side
   For ration beneficiaries, Smart Sack
   improves transparency by giving better
   visibility into ration availability and
   expected stock status. Instead of
   depending entirely on manual
   communication from the ration shop,
   customers can benefit from a system
   that helps confirm whether grain stock
   is available and whether the
   distribution process is running
   normally.In a full implementation, the
   customer-facing side can show:

   *whether ration stock is available
   *the type of grain currently in stock
   *estimated availability / upcoming
   refill status
   *more confidence that distribution is       being handled properly

2.Retailer / Ration Shop Side
  For ration shop operators and warehouse    handlers, Smart Sack acts as a smart       stock-monitoring dashboard. It helps       them keep track of:

*grain sack quantity / weight moisture      levels
 *spoilage risk
 *tamper alerts
 *location-wise warehouse inventory
 *overall stock visibility across sacks.

⚙️ How Smart Sack Works
 Smart Sack is designed as a monitoring     workflow where sensor data from each       grain sack is collected and processed      through a controller/dashboard system.
 
 Basic workflow:
 1.Each ration sack is monitored for          parameters such as weight/quantity,        moisture, and tamper condition.
 2.Sensor readings are passed to the          microcontroller / monitoring system.
 3.The data is processed and stored in the    system in a structured form.
 4.The dashboard analyzes the sack’s          condition and labels issues such as        high spoilage risk or tampering.
 5.Retailers can monitor all sacks from a    central dashboard, while customers can     access a simplified ration-status view.
The idea is to transform sacks from passive storage units into active inventory nodes that continuously report their status.

🧾 Role of the JSON Input File in Smart Sack
Just like EcoWatt used a power_data.json file for appliance-level energy data, Smart Sack uses a structured JSON dataset IP3.json as the core input for sack monitoring and simulation.
The uploaded file contains warehouse-wise ration sack records. Each warehouse entry includes:
*warehouse ID
*location
*a list of sacks stored in that warehouse

Each sack record contains fields such as:
*sack ID
*grain type (Boiled Rice, Matta Rice,                   Wheat, Maize, etc.)
*weight in kg
*moisture percentage
*tamper alert status
*spoilage risk
*QR code for identification

Why this JSON file is important?
This JSON file acts as the data backbone of the Smart Sack system. It allows the program to simulate and monitor ration stock in a structured, warehouse-wise way rather than as random values. By storing grain type, sack quantity, moisture level, spoilage risk, and tamper state for every sack, the JSON file helps Smart Sack:

*track inventory across multiple ration-shop/warehouse locations
*evaluate which sacks are at higher spoilage risk
*flag sacks that may need attention due to  moisture or tampering
*support dashboard-level visualization and  stock reporting
*make the system scalable across multiple   ration outlets.

In other words, the JSON file is what makes Smart Sack behave like a real stock-monitoring platform instead of just a static demo.

🚀 Key Features:
*Warehouse-wise grain sack monitoring
*Sack-level quantity / weight tracking
*Moisture-based spoilage risk visibility
*Tamper alert monitoring
*QR-based sack identification
*Retailer dashboard for stock overview
  Customer-facing ration availability        visibility
*Better transparency in ration distribution
*Improved inventory control and reduced manual checking
*Potential for future integration with IoT sensors and live dashboards.

🏪 Customer Base / Target Users

Smart Sack is mainly designed for:

1.Retail / Operations Side
 * Ration shop owners and operators
 * Government distribution centers
 * Warehouse managers handling grain sacks
 * Public distribution system                 administrators.

2.Customer Side
* Ration card beneficiaries
* Families depending on public               distribution  supplies
* Communities that need reliable             visibility  into ration availability.

🌾 Use Case of Smart Sack:

Smart Sack is meant to be used in ration shops, local storage facilities, and public grain warehouses where food sacks need continuous tracking. Instead of waiting until stock is manually checked, the system helps identify issues earlier and keeps inventory information more organized.
Example use case:
A ration shop receives multiple sacks of rice, wheat, and maize from a warehouse. Each sack is registered in the Smart Sack system with details such as weight, moisture level, spoilage risk, and QR identification.
As stock is handled, the retailer dashboard can show:
* which sacks are healthy and ready for      distribution
* which sacks have higher moisture and may   spoil sooner
* whether any sack has been flagged for      tampering
* which location is running low on a         certain grain type.

On the customer side, beneficiaries can be given a simple view of ration availability and stock readiness, improving trust and transparency in the system.

💡 Business / Product Vision
 Smart Sack was designed not just as a      monitoring concept, but as a scalable      digital solution for public distribution   logistics. In a larger deployment, the     platform could support:
*Centralized monitoring of ration shops     across districts
*Live warehouse-to-shop stock visibility
 automated low-stock alerts
*Spoilage prevention analytics
*QR-based sack traceability

This makes Smart Sack useful not only as a technical project, but also as a practical public-sector inventory solution.


