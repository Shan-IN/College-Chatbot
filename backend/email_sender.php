<?php
use PHPMailer\PHPMailer\PHPMailer;
use PHPMailer\PHPMailer\Exception;

// Load Composer's autoload
require '../vendor/autoload.php';
require 'db_config.php';  // Database connection

// Enable error reporting for debugging
error_reporting(E_ALL);
ini_set('display_errors', 1);

// Load email credentials from .env
$dotenv = parse_ini_file(__DIR__ . "/.env");

// Get today's day name
$today = date("l");

// ✅ Fetch all students and their timetable
$students_query = "SELECT s.email, s.course_name, t.period, t.subject, t.start_time, t.end_time 
                   FROM students s 
                   JOIN timetable t ON s.course_name = t.course_name 
                   WHERE t.day = ?";
$stmt = $conn->prepare($students_query);
$stmt->bind_param("s", $today);
$stmt->execute();
$students_result = $stmt->get_result();

// ✅ Organize student timetables by email
$student_timetables = [];
while ($row = $students_result->fetch_assoc()) {
    if (!empty($row['email'])) {
        $email = $row['email'];
        $entry = "Period {$row['period']}: {$row['subject']} ({$row['start_time']} - {$row['end_time']})";
        $student_timetables[$email][] = $entry;
    }
}
$stmt->close();

// ✅ Fetch all staff and their timetable
$staff_query = "SELECT f.email, t.period, t.subject, t.start_time, t.end_time 
                FROM faculty f 
                JOIN staff_timetable t ON f.faculty_name = t.faculty_name 
                WHERE t.day = ?";
$stmt = $conn->prepare($staff_query);
$stmt->bind_param("s", $today);
$stmt->execute();
$staff_result = $stmt->get_result();

// ✅ Organize staff timetables by email
$staff_timetables = [];
while ($row = $staff_result->fetch_assoc()) {
    if (!empty($row['email'])) {
        $email = $row['email'];
        $entry = "Period {$row['period']}: {$row['subject']} ({$row['start_time']} - {$row['end_time']})";
        $staff_timetables[$email][] = $entry;
    }
}
$stmt->close();

// ✅ Function to send emails
function sendEmail($email, $timetable, $dotenv) {
    $mail = new PHPMailer(true);
    try {
        $mail->SMTPDebug = 2;  // Enable debugging
        $mail->isSMTP();
        $mail->Host = 'smtp.gmail.com';
        $mail->SMTPAuth = true;
        $mail->Username = $dotenv['EMAIL_USERNAME'];
        $mail->Password = $dotenv['EMAIL_PASSWORD'];
        $mail->SMTPSecure = PHPMailer::ENCRYPTION_STARTTLS;
        $mail->Port = 587;

        $mail->setFrom($dotenv['EMAIL_USERNAME'], 'College Bot');
        $mail->addAddress($email);
        $mail->Subject = "Today's Timetable";
        $mail->Body = "Hello,\n\nHere is your timetable for today:\n\n" . implode("\n", $timetable) . "\n\nRegards,\nCollege Bot";

        $mail->send();
        echo "✅ Email sent successfully to $email\n";
    } catch (Exception $e) {
        $errorMessage = "❌ Email failed for $email: " . $mail->ErrorInfo . "\n";
        echo $errorMessage;
        file_put_contents("email_errors.log", $errorMessage, FILE_APPEND);
    }
}

// ✅ Send emails only if timetable exists
if (!empty($student_timetables)) {
    foreach ($student_timetables as $email => $timetable) {
        sendEmail($email, $timetable, $dotenv);
    }
}

if (!empty($staff_timetables)) {
    foreach ($staff_timetables as $email => $timetable) {
        sendEmail($email, $timetable, $dotenv);
    }
}

// ✅ Close the database connection
$conn->close();
?>
