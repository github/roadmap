# ☁️ Azure Storage Module (PichaiTK SaaS Integration)

## Overview
This module integrates Azure Storage into the SaaS Unicorn Architecture.

---

## 1. Scenario Mapping to SaaS

### 1. IT Training / Dev Environment
- Use: Azure Storage Account (Standard)
- Purpose: Testing, logs, staging data
- Security: Private + RBAC

### 2. Public Website Storage
- Use: Azure Blob Storage (Public)
- Enable:
  - Anonymous access
  - Static website hosting
  - Soft delete + versioning

### 3. Private Company Documents
- Use: Blob Storage (Private Containers)
- Features:
  - SAS Token (Shared Access Signature)
  - Encryption
  - Access control (RBAC)

### 4. Shared File Storage + App Storage
- Use: Azure Files
- Mount as shared drive (SMB/NFS)
- Connect to backend services

---

## 2. Architecture Integration

```plaintext
Frontend → API → Azure Storage
                    ├── Blob (public/private)
                    ├── Files (shared)
                    └── Backup + Lifecycle
```

---

## 3. Example: Upload to Azure Blob

```js
import { BlobServiceClient } from "@azure/storage-blob";

const client = new BlobServiceClient(process.env.AZURE_STORAGE);
const container = client.getContainerClient("uploads");

await container.uploadBlockBlob("file.txt", data, data.length);
```

---

## 4. Security Best Practices

- Use Managed Identity
- Avoid exposing keys
- Use SAS for temporary access
- Enable encryption at rest

---

## 5. Lifecycle Management

- Hot → Cool → Archive tiers
- Auto-delete old logs

---

## 6. SaaS Use Cases

- User uploads (images, docs)
- AI dataset storage
- Backup system
- CDN integration

---

## Author
PichaiTK
Contact: tootack__@outlook.co.th
