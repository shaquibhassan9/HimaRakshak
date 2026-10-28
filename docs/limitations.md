# HimaRakshak Limitations, Operational Constraints & Future Work

This document provides a transparent, candid accounting of the operational assumptions, scientific boundaries, and future enhancements of the HimaRakshak platform.

---

## 1. Scientific & Machine Learning Limitations

1. **Synthetic Training Baseline for Hackathon Prototype:**
   - The initial models (XGBoost Flash-Flood v2.1 and XGBoost Landslide v2.1) are trained on a high-fidelity synthetic Himalayan hydro-meteorological baseline reflecting verified physical relationships.
   - While the feature correlations and mathematical dynamics match empirical events, **the model is not yet validated on multi-decadal real gauge records across all seasons**.
2. **Static vs Dynamic Landslide Distinction:**
   - The system distinguishes between inherent geomorphic susceptibility and dynamic precipitation triggering. However, real-time pore-water pressure depends on subsurface hydro-geology that satellite radar cannot directly observe.
3. **Local Topographic Variability:**
   - Steep mountain micro-climates can generate hyper-localized cloudbursts within a 2-kilometer valley radius that coarse 10-km satellite grids (NASA GPM IMERG) may detect with a 30-minute latency.

---

## 2. Operational & Legal Constraints

1. **Decision-Support Prototype, Not Official Disaster Authority:**
   - HimaRakshak is an engineering prototype designed to assist emergency operations centers.
   - **It does NOT have legal authority to issue mandatory public evacuation orders.** Public warnings in India are legally mandated by District Magistrates under the Disaster Management Act, 2005.
2. **Candidate Evacuation Routes:**
   - Evacuation routes calculated by the NetworkX engine are labeled as **LOWER-RISK CANDIDATE ROUTES**.
   - HimaRakshak never guarantees absolute safety on mountain roads during severe monsoon events, as unexpected rockfalls can occur at any moment.

---

## 3. Deployment Requirements for Production Readiness

To deploy HimaRakshak as an active government early warning operations platform, the following integrations are required:
1. **Central Water Commission (CWC) Telemetry Integration:** Direct API ingestion from automated water-level radar gauges installed along the Alaknanda, Bhagirathi, and Mandakini rivers.
2. **Geological Survey of India (GSI) NLSM Database:** Full ingestion of the 1:50,000 scale National Landslide Susceptibility Mapping database.
3. **India Meteorological Department (IMD) Radar Network:** Ingestion of live Doppler Weather Radar (DWR) scans from Mukteshwar, Surkanda Devi, and Srinagar (Uttarakhand).
4. **District Emergency Operations Centers (DEOC) CAP Bridge:** Direct integration with NDMA's Sachet CAP platform for authorized broadcast SMS dissemination.

---

## 4. Planned Future Enhancements

- **PostGIS / PostgreSQL Spatial Database:** Migration from SQLite/GeoJSON files to high-performance spatial database for state-wide scaling.
- **Drone / UAV Telemetry Ingestion:** Aerial reconnaissance video feeds for automatic roadway obstruction detection using computer vision.
- **Multilingual Public Portal:** Offline-capable progressive web app (PWA) with voice alerts in Hindi, Garhwali, and Kumaoni dialects.
