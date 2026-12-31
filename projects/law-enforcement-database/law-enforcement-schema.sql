
-- Table: Criminal
CREATE TABLE Criminal (
    criminal_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    dob DATE,
    gender VARCHAR(10)
);

-- Table: Jail
CREATE TABLE Jail (
    jail_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    location VARCHAR(100),
    capacity INT
);

-- Relationship: is_in (with descriptive attributes)
CREATE TABLE Is_In (
    criminal_id INT,
    jail_id INT,
    cell_number VARCHAR(10),
    entry_date DATE,
    release_date DATE,
    PRIMARY KEY (criminal_id, jail_id, entry_date),
    FOREIGN KEY (criminal_id) REFERENCES Criminal(criminal_id) ON DELETE CASCADE,
    FOREIGN KEY (jail_id) REFERENCES Jail(jail_id) ON DELETE CASCADE
);

-- Table: Officer
CREATE TABLE Officer (
    officer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    rank VARCHAR(50),
    department VARCHAR(100),
    employment_status VARCHAR(50)
);

-- Table: User_Account
CREATE TABLE User_Account (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE,
    hashed_password VARCHAR(255),
    role VARCHAR(50),
    officer_id INT UNIQUE,
    FOREIGN KEY (officer_id) REFERENCES Officer(officer_id) ON DELETE CASCADE
);

-- Table: Investigation
CREATE TABLE Investigation (
    investigation_id INT AUTO_INCREMENT PRIMARY KEY,
    case_title VARCHAR(100),
    status VARCHAR(50),
    start_date DATE,
    end_date DATE
);

-- Relationship: assigned_to
CREATE TABLE Assigned_To (
    investigation_id INT,
    officer_id INT,
    PRIMARY KEY (investigation_id, officer_id),
    FOREIGN KEY (investigation_id) REFERENCES Investigation(investigation_id) ON DELETE CASCADE,
    FOREIGN KEY (officer_id) REFERENCES Officer(officer_id) ON DELETE CASCADE
);

-- Table: Location
CREATE TABLE Location (
    location_id INT AUTO_INCREMENT PRIMARY KEY,
    location_type VARCHAR(50),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(10)
);

-- Relationship: involves (Investigation - Location)
CREATE TABLE Involves_Location (
    investigation_id INT,
    location_id INT,
    PRIMARY KEY (investigation_id, location_id),
    FOREIGN KEY (investigation_id) REFERENCES Investigation(investigation_id) ON DELETE CASCADE,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE CASCADE
);

-- Table: Record
CREATE TABLE Record (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    offense VARCHAR(100),
    penalty VARCHAR(100),
    status VARCHAR(50),
    criminal_id INT,
    investigation_id INT,
    FOREIGN KEY (criminal_id) REFERENCES Criminal(criminal_id) ON DELETE CASCADE,
    FOREIGN KEY (investigation_id) REFERENCES Investigation(investigation_id) ON DELETE CASCADE
);

-- Table: Asset
CREATE TABLE Asset (
    asset_id INT AUTO_INCREMENT PRIMARY KEY,
    type VARCHAR(50),
    description VARCHAR(255),
    status VARCHAR(50)
);

-- Relationship: uses (Officer - Asset)
CREATE TABLE Uses_Asset (
    officer_id INT,
    asset_id INT,
    PRIMARY KEY (officer_id, asset_id),
    FOREIGN KEY (officer_id) REFERENCES Officer(officer_id) ON DELETE CASCADE,
    FOREIGN KEY (asset_id) REFERENCES Asset(asset_id) ON DELETE CASCADE
);

-- Table: Case_Report
CREATE TABLE Case_Report (
    report_id INT AUTO_INCREMENT PRIMARY KEY,
    investigation_id INT,
    submitted_by INT,
    summary TEXT,
    report_date DATE,
    FOREIGN KEY (investigation_id) REFERENCES Investigation(investigation_id) ON DELETE CASCADE,
    FOREIGN KEY (submitted_by) REFERENCES Officer(officer_id) ON DELETE CASCADE
);
