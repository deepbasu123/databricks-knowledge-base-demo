# Data Classification

How Acme classifies data and the handling rules for each level. Knowing the classification of what you're working with tells you how to store, share, and protect it.

## The four levels

| Level | Description | Examples |
|-------|-------------|----------|
| Public | Cleared for anyone | Marketing pages, published docs |
| Internal | For employees, low harm if leaked | Org charts, internal wikis, most email |
| Confidential | Sensitive, real harm if leaked | Customer data, contracts, source code |
| Restricted | Highest sensitivity, severe harm | Secrets, credentials, regulated personal data |

When you're unsure, treat data as the more sensitive level until you confirm otherwise.

## Handling rules

### Public
- Share freely.
- Still check accuracy before publishing externally.

### Internal
- Keep inside Acme. Don't post in public forums.
- Use company accounts and devices.

### Confidential
- Share only with people who need it for their work.
- Store in approved systems, never on personal devices or accounts.
- Encrypt in transit. Don't email large customer datasets around; link to the approved store instead.
- Access should be logged.

### Restricted
- Strictly need-to-know, with explicit approval.
- Store only in the designated secured systems (for example, the secrets manager for credentials).
- Never paste into chat, tickets, or code.
- Access is audited and reviewed regularly.

## Labeling

Where the tooling supports it, label documents and datasets with their classification. A clear label saves the next person from guessing and handling something wrong.

## Sharing externally

Sharing Confidential or Restricted data outside Acme requires a contractual basis (like an NDA or data processing agreement) and approval. When in doubt, ask Security before sending.

## Handling a mistake

If sensitive data ends up somewhere it shouldn't (wrong recipient, public repo, personal drive), report it to Security right away. Fast reporting limits the damage, and you won't be punished for an honest mistake reported promptly. Trying to quietly cover it up is the actual problem.

## Disposal

Delete data you no longer need, especially Confidential and Restricted. Use approved deletion methods; don't just move files to a trash folder and forget them.
