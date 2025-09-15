# LangGraph Incident Analysis Workflow

## Workflow Architecture

```mermaid
graph TD
    A[🚀 Start Analysis] --> B[📋 Gather Incident Details]
    B --> C[📊 Query System Logs]
    C --> D[🔄 Query Change Records]
    D --> E[📈 Query Metrics Data]
    E --> F[🔍 Find Similar Past Incidents]
    F --> G[🤖 AI Analysis with LLM]
    G --> H[📝 Generate Summary]
    H --> I[✅ Complete Analysis]

    %% Step Details
    B --> B1[Load incident_details.csv<br/>Extract incident metadata]
    C --> C1[Load logs.csv<br/>Filter by incident ID & time]
    D --> D1[Load change_control.csv<br/>Find related deployments]
    E --> E1[Load metrics.csv<br/>Identify critical thresholds]
    F --> F1[Load past_incidents.csv<br/>Calculate similarity scores]
    G --> G1[Create engineering prompt<br/>Send to Ollama LLM<br/>Parse structured response]
    H --> H1[Combine all evidence<br/>Generate final report]

    %% Progress Tracking
    B -.-> P1[Progress: 10%<br/>Gathering incident details...]
    C -.-> P2[Progress: 25%<br/>Analyzing system logs...]
    D -.-> P3[Progress: 40%<br/>Checking change control...]
    E -.-> P4[Progress: 55%<br/>Gathering system metrics...]
    F -.-> P5[Progress: 70%<br/>Finding similar incidents...]
    G -.-> P6[Progress: 85%<br/>Running AI analysis...]
    H -.-> P7[Progress: 95%<br/>Finalizing analysis...]
    I -.-> P8[Progress: 100%<br/>Analysis complete!]

    %% Data Sources
    subgraph "📁 Data Sources"
        DS1[incident_details.csv]
        DS2[logs.csv]
        DS3[change_control.csv]
        DS4[metrics.csv]
        DS5[past_incidents.csv]
    end

    B1 --> DS1
    C1 --> DS2
    D1 --> DS3
    E1 --> DS4
    F1 --> DS5

    %% Error Handling
    B --> EB[Error: Incident not found]
    C --> EC[Error: Log query failed]
    D --> ED[Error: Change query failed]
    E --> EE[Error: Metrics unavailable]
    F --> EF[Error: Past incidents unavailable]
    G --> EG[Error: LLM unavailable<br/>→ Fallback analysis]

    EB --> FB[Fallback: Default incident data]
    EC --> FC[Fallback: Empty log set]
    ED --> FD[Fallback: No changes found]
    EE --> FE[Fallback: No metrics data]
    EF --> FF[Fallback: No historical data]
    EG --> FG[Fallback: Rule-based analysis]

    FB --> C
    FC --> D
    FD --> E
    FE --> F
    FF --> G
    FG --> H

    %% Styling
    classDef startEnd fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    classDef process fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef data fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    classDef progress fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef error fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef fallback fill:#fafafa,stroke:#424242,stroke-width:2px

    class A,I startEnd
    class B,C,D,E,F,G,H process
    class DS1,DS2,DS3,DS4,DS5,B1,C1,D1,E1,F1,G1,H1 data
    class P1,P2,P3,P4,P5,P6,P7,P8 progress
    class EB,EC,ED,EE,EF,EG error
    class FB,FC,FD,FE,FF,FG fallback
```

## Analysis Output Structure

```mermaid
graph LR
    subgraph "🔍 Engineering-Focused Analysis"
        A[Root Cause Hypothesis] --> B[Evidence Summary]
        B --> B1[Log Analysis]
        B --> B2[Change Correlation]
        B --> B3[Metric Analysis]
        B --> B4[Historical Pattern]
        
        A --> C[Technical Findings]
        A --> D[Immediate Actions]
        A --> E[Preventive Measures]
        A --> F[Confidence Assessment]
        A --> G[Time Estimate]
    end

    subgraph "📊 Evidence Sources"
        L[System Logs<br/>• Error patterns<br/>• Timestamps<br/>• Services affected]
        CH[Change Control<br/>• Recent deployments<br/>• Service correlations<br/>• Change status]
        M[Metrics Data<br/>• Critical thresholds<br/>• Performance impact<br/>• Resource usage]
        H[Historical Incidents<br/>• Similar patterns<br/>• Proven resolutions<br/>• Duration data]
    end

    L --> B1
    CH --> B2
    M --> B3
    H --> B4

    classDef analysis fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef evidence fill:#f1f8e9,stroke:#33691e,stroke-width:2px
    classDef details fill:#fce4ec,stroke:#ad1457,stroke-width:2px

    class A,B,C,D,E,F,G analysis
    class L,CH,M,H evidence
    class B1,B2,B3,B4 details
```

## Key Features

1. **Progress Tracking**: Real-time updates with percentage completion
2. **Evidence-Based Analysis**: Facts from actual system data, not speculation
3. **Error Resilience**: Fallback mechanisms for each data source
4. **Engineering Focus**: Technical findings with specific references
5. **Historical Context**: Pattern matching with past incident resolutions
6. **Confidence Assessment**: Transparency about analysis quality

## Data Flow

1. **Incident Details** → Basic incident metadata and context
2. **System Logs** → Error patterns, timestamps, affected services
3. **Change Control** → Recent deployments and their correlation to the incident
4. **Metrics Data** → Performance thresholds, resource usage, anomalies
5. **Past Incidents** → Similar patterns and their proven resolutions
6. **AI Analysis** → LLM processes all evidence to generate structured findings
7. **Final Report** → Engineering-focused analysis with confidence assessment