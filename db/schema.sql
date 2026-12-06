-- Hokie Food Swiper schema.
-- Load this first, then seed.sql. Running it again drops and recreates every table.

CREATE DATABASE IF NOT EXISTS hokie_food_swiper;
USE hokie_food_swiper;

DROP TABLE IF EXISTS swipe;
DROP TABLE IF EXISTS dish_tag;
DROP TABLE IF EXISTS dish;
DROP TABLE IF EXISTS tag;
DROP TABLE IF EXISTS location;
DROP TABLE IF EXISTS student;

-- A place in Blacksburg where Dishes are sold.
CREATE TABLE location (
    location_id INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    area        ENUM('On campus', 'Downtown') NOT NULL
);

-- A single menu item sold at exactly one Location.
-- A Location cannot be deleted while it still has Dishes (ON DELETE RESTRICT).
CREATE TABLE dish (
    dish_id     INT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    name        VARCHAR(100) NOT NULL,
    price       DECIMAL(5, 2) NOT NULL,
    description VARCHAR(500) NOT NULL,  -- required, so Students with allergies can check
    CONSTRAINT fk_dish_location FOREIGN KEY (location_id)
        REFERENCES location (location_id) ON DELETE RESTRICT,
    CONSTRAINT uq_dish_name_per_location UNIQUE (location_id, name),
    CONSTRAINT ck_dish_price CHECK (price >= 0 AND price <= 100)
);

-- A dietary label. Seeded only; there are no screens to edit Tags.
CREATE TABLE tag (
    tag_id INT AUTO_INCREMENT PRIMARY KEY,
    name   VARCHAR(50) NOT NULL UNIQUE
);

-- Many-to-many: Dish <-> Tag.
CREATE TABLE dish_tag (
    dish_id INT NOT NULL,
    tag_id  INT NOT NULL,
    PRIMARY KEY (dish_id, tag_id),
    CONSTRAINT fk_dish_tag_dish FOREIGN KEY (dish_id)
        REFERENCES dish (dish_id) ON DELETE CASCADE,
    CONSTRAINT fk_dish_tag_tag FOREIGN KEY (tag_id)
        REFERENCES tag (tag_id) ON DELETE CASCADE
);

-- A person who swipes on Dishes. No password.
CREATE TABLE student (
    student_id   INT AUTO_INCREMENT PRIMARY KEY,
    display_name VARCHAR(50) NOT NULL UNIQUE
);

-- Many-to-many: Student <-> Dish. One Swipe per Student per Dish.
CREATE TABLE swipe (
    student_id INT NOT NULL,
    dish_id    INT NOT NULL,
    verdict    ENUM('Like', 'Pass') NOT NULL,
    swiped_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id, dish_id),
    CONSTRAINT fk_swipe_student FOREIGN KEY (student_id)
        REFERENCES student (student_id) ON DELETE CASCADE,
    CONSTRAINT fk_swipe_dish FOREIGN KEY (dish_id)
        REFERENCES dish (dish_id) ON DELETE CASCADE
);
