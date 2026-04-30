CREATE TABLE drawings (
    id INT IDENTITY(1,1) PRIMARY KEY,
    part_name NVARCHAR(255) NOT NULL,
    file_path NVARCHAR(500),
    file_hash NVARCHAR(32) NOT NULL,
    release_time DATETIME DEFAULT GETDATE()
);