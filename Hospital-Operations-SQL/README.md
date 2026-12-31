# Hospital Operations Analytics | Oracle SQL

**How can a hospital compare appointment and prescription costs without counting either twice?** This Oracle SQL project uses a relational database to answer that question and track department budgets, appointment activity and medication inventory.

**Rishi Raj Das** · Seneca Polytechnic · BDD200

**7 tables** · **8 foreign keys** · **140 sample rows** · **20 reporting queries**

[Explore the SQL](./hospital.sql) · [View the full ERD](./docs/hospital-erd.svg) · [Open the original draw.io file, page 2](./docs/Final_ERD.drawio)

## Database design

The seven tables connect patients and doctors through appointments, medical records and prescriptions. A foreign key links each prescription to a medication, so the cost report can use the catalogue price and the quantity prescribed.

[![Hospital ERD showing all seven tables. The three central tables connect doctors and patients.](./docs/hospital-erd.svg)](./docs/hospital-erd.svg)

## Reporting without double counting

If a patient has two appointments and three prescriptions, joining both tables on patient ID produces six rows. Summing costs across those rows would count each appointment three times and each prescription twice.

[The patient cost query](./hospital.sql#L286-L302) groups each cost type by patient **before** combining the two results with `UNION`. For patient 1, the sample data yields **$250.00** in appointment costs and **$465.00** in prescription value (30 × $15.50).

## Explore the queries

| Operational question | SQL technique | Sample result |
|:--|:--|:--|
| [Where do doctor salaries exceed the department budget?](./hospital.sql#L251-L260) | `JOIN`, `SUM`, `GROUP BY`, `HAVING` | 0 of 20 departments |
| [Which prescribed medication IDs are missing from the catalogue?](./hospital.sql#L272-L277) | `MINUS` and foreign key validation | 0 unmatched IDs |
| [How many appointments does each patient have, including those with zero?](./hospital.sql#L392-L400) | `LEFT OUTER JOIN`, `COUNT` on appointment ID | 20 patients, 1 appointment each |
| [What are the average and range of appointment costs?](./hospital.sql#L423-L429) | `MIN`, `MAX`, `AVG`, `COUNT` | $326.75 average, $150–$800 range |

## Run the project

Open [hospital.sql](./hospital.sql) in Oracle SQL Developer using an **empty practice schema**. Choose **Run Script (F5)** once to create the tables, load 20 rows per table and run the reports. To repeat a report, select just that query and run it.
