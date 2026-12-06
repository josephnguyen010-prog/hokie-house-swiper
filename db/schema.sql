-- Hokie House Swiper schema.
-- Load this first, then seed.sql. Running it again drops and recreates every table.

CREATE DATABASE IF NOT EXISTS hokie_house_swiper;
USE hokie_house_swiper;

DROP TABLE IF EXISTS bus_stop;
DROP TABLE IF EXISTS hunt_member;
DROP TABLE IF EXISTS house_hunt;
DROP TABLE IF EXISTS swipe;
DROP TABLE IF EXISTS floor_plan_amenity;
DROP TABLE IF EXISTS floor_plan;
DROP TABLE IF EXISTS amenity;
DROP TABLE IF EXISTS complex;
DROP TABLE IF EXISTS student;

-- An apartment community in Blacksburg.
CREATE TABLE complex (
    complex_id INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    address    VARCHAR(200) NOT NULL,
    commute    ENUM('Walk to campus', 'Bus route', 'Car needed') NOT NULL,
    home_type  ENUM('Apartment', 'Townhouse', 'House', 'Duplex') NOT NULL DEFAULT 'Apartment',
    -- Where it is, for the map and the distance to campus. Optional: a Complex without them isn't mapped.
    lat        DECIMAL(9, 6) NULL,
    lng        DECIMAL(9, 6) NULL
);

-- One leasable layout at exactly one Complex. Rent is per person per month.
-- A Complex cannot be deleted while it still has Floor plans (ON DELETE RESTRICT).
CREATE TABLE floor_plan (
    floor_plan_id INT AUTO_INCREMENT PRIMARY KEY,
    complex_id    INT NOT NULL,
    name          VARCHAR(100) NOT NULL,
    beds          TINYINT NOT NULL,
    baths         DECIMAL(2, 1) NOT NULL,
    rent          DECIMAL(6, 2) NOT NULL,
    description   VARCHAR(500) NOT NULL,
    CONSTRAINT fk_floor_plan_complex FOREIGN KEY (complex_id)
        REFERENCES complex (complex_id) ON DELETE RESTRICT,
    CONSTRAINT uq_floor_plan_name_per_complex UNIQUE (complex_id, name),
    CONSTRAINT ck_floor_plan_beds CHECK (beds BETWEEN 1 AND 6),
    CONSTRAINT ck_floor_plan_baths CHECK (baths BETWEEN 1 AND 6 AND baths * 2 = FLOOR(baths * 2)),
    CONSTRAINT ck_floor_plan_rent CHECK (rent BETWEEN 200 AND 2500)
);

-- A feature a Floor plan offers. Seeded only; there are no screens to edit Amenities.
CREATE TABLE amenity (
    amenity_id INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(50) NOT NULL UNIQUE
);

-- Many-to-many: Floor plan <-> Amenity.
CREATE TABLE floor_plan_amenity (
    floor_plan_id INT NOT NULL,
    amenity_id    INT NOT NULL,
    PRIMARY KEY (floor_plan_id, amenity_id),
    CONSTRAINT fk_fpa_floor_plan FOREIGN KEY (floor_plan_id)
        REFERENCES floor_plan (floor_plan_id) ON DELETE CASCADE,
    CONSTRAINT fk_fpa_amenity FOREIGN KEY (amenity_id)
        REFERENCES amenity (amenity_id) ON DELETE CASCADE
);

-- A person who swipes on Floor plans. No password.
CREATE TABLE student (
    student_id   INT AUTO_INCREMENT PRIMARY KEY,
    display_name VARCHAR(50) NOT NULL UNIQUE
);

-- Many-to-many: Student <-> Floor plan. One Swipe per Student per Floor plan.
CREATE TABLE swipe (
    student_id    INT NOT NULL,
    floor_plan_id INT NOT NULL,
    verdict       ENUM('Like', 'Pass') NOT NULL,
    swiped_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id, floor_plan_id),
    CONSTRAINT fk_swipe_student FOREIGN KEY (student_id)
        REFERENCES student (student_id) ON DELETE CASCADE,
    CONSTRAINT fk_swipe_floor_plan FOREIGN KEY (floor_plan_id)
        REFERENCES floor_plan (floor_plan_id) ON DELETE CASCADE
);

-- A House hunt: a group of Students looking for one place together.
CREATE TABLE house_hunt (
    hunt_id INT AUTO_INCREMENT PRIMARY KEY,
    name    VARCHAR(50) NOT NULL
);

-- Who is in each House hunt. A Student is in at most one. Each member's maximum rent
-- is private to them: the group only ever sees the lowest, as a filter.
CREATE TABLE hunt_member (
    student_id INT PRIMARY KEY,
    hunt_id    INT NOT NULL,
    max_rent   DECIMAL(7, 2) NULL,
    CONSTRAINT fk_member_student FOREIGN KEY (student_id)
        REFERENCES student (student_id) ON DELETE CASCADE,
    CONSTRAINT fk_member_hunt FOREIGN KEY (hunt_id)
        REFERENCES house_hunt (hunt_id) ON DELETE CASCADE
);

-- Blacksburg Transit stops, from OpenStreetMap (ODbL), for the stops nearest each place.
CREATE TABLE bus_stop (
    stop_id INT AUTO_INCREMENT PRIMARY KEY,
    osm_id  BIGINT NOT NULL UNIQUE,
    name    VARCHAR(100) NOT NULL,
    lat     DECIMAL(9, 6) NOT NULL,
    lng     DECIMAL(9, 6) NOT NULL
);
