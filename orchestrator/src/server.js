const express = require('express');
const axios = require('axios');
const path = require('path');
const app = express();
const PORT = 3000;
const ML_ENGINE_URL = 'http://localhost:8002';
const DATA_GEN_URL = 'http://localhost:8001';

app.use(express.json());
app.use(express.static(path.join(__dirname, '../../dashboard')));

// State management for incidents
const incidents = [];

// Periodic check for anomalies (The "Watchdog")
setInterval(async () => {
    try {
        const response = await axios.get(`${ML_ENGINE_URL}/detect`);
        const { anomalies } = response.data;

        if (anomalies && Object.keys(anomalies).length > 0) {
            for (const [service, message] of Object.entries(anomalies)) {
                // Avoid duplicate active incidents for the same service
                const active = incidents.find(i => i.service === service && i.status !== 'Resolved');
                if (!active) {
                    console.log(`[WATCHDOG] New anomaly detected in ${service}: ${message}`);

                    const incident = {
                        id: incidents.length + 1,
                        service,
                        timestamp: new Date().toISOString(),
                        status: 'Detected',
                        rca: null,
                        remediation: null
                    };
                    incidents.push(incident);

                    // Trigger RCA
                    try {
                        console.log(`[ORCHESTRATOR] Analyzing ${service}...`);
                        await new Promise(resolve => setTimeout(resolve, 2000)); // Delay for effect
                        const rcaRes = await axios.get(`${ML_ENGINE_URL}/rca`, {
                            params: { service, timestamp: incident.timestamp }
                        });
                        incident.rca = rcaRes.data.rca;
                        incident.status = 'Analyzing';

                        await new Promise(resolve => setTimeout(resolve, 2000)); // Delay before remediation
                        await triggerRemediation(incident);
                    } catch (e) {
                        console.error(`RCA failed for ${service}: ${e.message}`);
                    }
                }
            }
        }
    } catch (error) {
        console.error(`Watchdog poll failed: ${error.message}`);
    }
}, 5000);

// Webhook for external alerts
app.post('/api/alerts', async (req, res) => {
    const { service, timestamp } = req.body;
    const incident = {
        id: incidents.length + 1,
        service,
        timestamp,
        status: 'Detected',
        rca: null,
        remediation: null
    };
    incidents.push(incident);
    try {
        const rcaResponse = await axios.get(`${ML_ENGINE_URL}/rca`, {
            params: { service, timestamp }
        });
        incident.rca = rcaResponse.data.rca;
        incident.status = 'Analyzing';
        await triggerRemediation(incident);
    } catch (error) {
        console.error(`Error during RCA/Remediation for ${service}: ${error.message}`);
    }
    res.status(200).json({ message: 'Alert processed' });
});

async function triggerRemediation(incident) {
    const rootCause = incident.rca?.root_cause || "";
    console.log(`[REMEDY] Attempting to resolve ${rootCause}...`);

    let action = "No action defined";
    if (rootCause.includes("CPU Exhaustion")) {
        action = "Scaling service instances...";
    } else if (rootCause.includes("Memory Leak")) {
        action = "Restarting service...";
    } else if (rootCause.includes("Database Connectivity")) {
        action = "Resetting DB connection pool...";
    } else if (rootCause.includes("Unoptimized Database Query")) {
        action = "Killing long running queries...";
    }

    incident.remediation = action;
    incident.status = 'Remediating';

    try {
        await new Promise(resolve => setTimeout(resolve, 2000)); // Delay to show 'Remediating' status
        await axios.post(`${DATA_GEN_URL}/fix`, { service: incident.service });
        console.log(`[REMEDY] Successfully sent fix request to data generator for ${incident.service}`);
    } catch (error) {
        console.error(`[REMEDY] Failed to fix ${incident.service}: ${error.message}`);
    }

    await new Promise(resolve => setTimeout(resolve, 2000));
    incident.status = 'Resolved';
    console.log(`[REMEDY] Incident marked as Resolved for ${incident.service}`);
}

app.get('/api/incidents', (req, res) => {
    res.json(incidents);
});

app.get('/api/health', (req, res) => {
    res.json({ status: 'OK', incidents_count: incidents.length });
});

app.listen(PORT, () => {
    console.log(`Orchestrator running on port ${PORT}`);
});
