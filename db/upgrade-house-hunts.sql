-- Adds House hunts to a database set up before them. Keeps every Student and Swipe.
-- Run once: docker exec -i mysql mysql -uroot -pchange-me hokie_house_swiper < db/upgrade-house-hunts.sql

CREATE TABLE IF NOT EXISTS house_hunt (
    hunt_id INT AUTO_INCREMENT PRIMARY KEY,
    name    VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS hunt_member (
    student_id INT PRIMARY KEY,
    hunt_id    INT NOT NULL,
    max_rent   DECIMAL(7, 2) NULL,
    CONSTRAINT fk_member_student FOREIGN KEY (student_id)
        REFERENCES student (student_id) ON DELETE CASCADE,
    CONSTRAINT fk_member_hunt FOREIGN KEY (hunt_id)
        REFERENCES house_hunt (hunt_id) ON DELETE CASCADE
);
