# Law Enforcement Data Management System

**CDS 302 Final Project | Summer 2025**

I designed a relational database in MySQL to model how a law enforcement agency could organize and manage information about officers, investigations, case reports, locations, assets and detention records. The goal was to create a centralized and structured system that maintained data integrity while supporting queries across related tables.

## Database design

- Designed a schema with 13 tables, including nine core entities and four junction tables.
- Created ER and relational diagrams to define entities, attributes, primary keys, foreign keys and relationships.
- Used junction tables and composite primary keys to represent many-to-many relationships, such as officer assignments to investigations and investigations associated with locations.
- Implemented the schema in MySQL with referential constraints, including cascading deletes where appropriate.

**Tools:** MySQL, SQL, relational database modeling, ER diagrams.

![Entity relationship diagram](entity-relationship-diagram.png)

[Relational schema diagram](relational-schema-diagram.png) | [MySQL schema](law-enforcement-schema.sql) | [Final report (PDF)](final-project-report.pdf)

## Running the schema

Create an empty local MySQL database for the project, select that database, and execute `law-enforcement-schema.sql`. The script defines the original tables and relationships; it does not contain actual personal records or credentials.

This was an academic database design project. It was not deployed at a law enforcement agency.
