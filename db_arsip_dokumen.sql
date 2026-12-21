-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3306
-- Generation Time: Dec 18, 2026 at 09:53 AM
-- Server version: 8.4.3
-- PHP Version: 8.4.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `db_arsip_dokumen`
--

-- --------------------------------------------------------

--
-- Table structure for table `documents`
--

CREATE TABLE `documents` (
  `id` int NOT NULL,
  `title` varchar(255) NOT NULL,
  `filename` varchar(255) NOT NULL,
  `share_token` varchar(64) DEFAULT NULL,
  `file_type` varchar(20) NOT NULL,
  `file_size` varchar(20) NOT NULL,
  `user_id` int NOT NULL,
  `uploaded_at` datetime NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `documents`
--

INSERT INTO `documents` (`id`, `title`, `filename`, `share_token`, `file_type`, `file_size`, `user_id`, `uploaded_at`) VALUES
(2, 'panitia prestasi 2026', '20261124124033_panitia_prestasi.pdf', 'mK9xQ2vLpR7nW4jT8bY1cA', 'PDF', '1.5 MB', 3, '2026-11-24 12:40:33'),
(3, 'panitia kip 2026', '20261124124052_panitia_kip_k.pdf', 'pH3zN6fCsD8kV2wX5qM9eB', 'PDF', '1.4 MB', 3, '2026-11-24 12:40:52'),
(4, 'sk surveyor 2026', '20261124124323_sk_surveyor_tracer_study_2026_bagi_lulusan_2025.pdf', 'rT7gB1nJyF4mL9xP2vK6hC', 'PDF', '1.0 MB', 3, '2026-11-24 12:43:23'),
(5, 'pembentukan himpunana Sistem Informasi FT 2026', '20261124124457_pembntukn_him_si_ft.pdf', 'wS4cV8kHqZ2pN5tR9jM3dE', 'PDF', '1.0 MB', 3, '2026-11-24 12:44:57'),
(6, 'pengurus himpunan mesin FT 2026', '20261124124807_pengurus_himpunan_mesin_ft.pdf', 'yL6bF3mWxK9rT2nQ7vP4gH', 'PDF', '1.4 MB', 3, '2026-11-24 12:48:08'),
(7, 'panitia pelaksana kegiatan pelatihan pengembangan karakter, wawasan kebangsaan dan bela negara', '20261201100810_panitia_pelaksana_kegiatan_pelatihan_pengembangan_karakter_wawasan_kebangsaan_dan_bela_negara.pdf', 'nD8pJ5zCrX3vK9wM2tB7qF', 'PDF', '1.6 MB', 1, '2026-12-01 10:08:11'),
(8, 'Panitia EAC 2026', '20261201101154_panitia_EAC_2026.pdf', 'qW2kM7hNvC6xP4rT8bL1jG', 'PDF', '1.6 MB', 1, '2026-12-01 10:11:55'),
(9, 'pembina lembaga kema 2025', '20261204201441_pembina_lembaga_kema_2025.pdf', 'tX9fR4cLyB7nV2wQ5mK8pJ', 'PDF', '1.5 MB', 1, '2026-12-04 20:14:41'),
(10, 'mahasiswa penerima beasiswa afirmasi', '20261208103813_Scan.pdf', 'vC3mK8pNzH5rW2tF9jQ6xL', 'PDF', '1.2 MB', 1, '2026-12-08 10:38:14'),
(11, 'panitia pelaksana kegiatan pembinaan mental wasbang 2025', '20261208212103_panitia_pelaksana_kegiatan_pembinaan_mental_wasbang_2025.pdf', 'zP5nT2wQxM8kC4rB7vH3yN', 'PDF', '1.5 MB', 1, '2026-12-08 21:21:03'),
(12, 'kip k 2025', '20261209101819_kip_k.pdf', 'bG7rV4xJmK2pN9tW5cQ8hP', 'PDF', '2.2 MB', 1, '2026-12-09 10:18:20'),
(13, 'baznas 2025', '20261209101847_beasiswa_baznas.pdf', 'cH9tW6yLpN4rM2vK8xB3qR', 'PDF', '1.5 MB', 1, '2026-12-09 10:18:47'),
(14, 'pembatalan kip 2025', '20261209101930_apa.pdf', 'dJ2vX8zMqP6tR4wC9nF5sT', 'PDF', '3.5 MB', 1, '2026-12-09 10:19:30'),
(15, 'bpi', '20261209102020_penerima_bpi.pdf', 'fK4wZ9bNrQ8vT6xD2pG7uV', 'PDF', '923.0 KB', 1, '2026-12-09 10:20:20');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('admin','user') NOT NULL DEFAULT 'user',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `password`, `role`, `created_at`) VALUES
(1, 'admin', 'scrypt:32768:8:1$HSqnjrJFzm4CCeni$cea6f3084528ef66862485146a65692ba567666b8f107f11e795eed3564aa174784706e9f81c9dcd1df71caef5bfa7df1e502b62b7108a47a9f95e7dc08b6daf', 'admin', '2026-11-24 04:32:04'),
(3, 'kemahasiswaan', 'scrypt:32768:8:1$5R4adxjNxAMw25Ev$1c78b64312944980c0c4b3225575b1dd3aaeb6d5e2a55033500624520eb9f5e69bf49e5f051a6520917c0d156a60416e4f352403c2d2350c5f33166fb5362d2d', 'user', '2026-11-24 04:35:51');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `documents`
--
ALTER TABLE `documents`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `share_token` (`share_token`),
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `documents`
--
ALTER TABLE `documents`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=16;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `documents`
--
ALTER TABLE `documents`
  ADD CONSTRAINT `documents_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
