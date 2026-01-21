<?php
header("Access-Control-Allow-Origin: *");
header("Content-Type: application/json");

$servername = "localhost";
$username = "root";
$password = "";
$database = "chatbot";

// Create connection
$conn = new mysqli($servername, $username, $password, $database);

// Check connection
if ($conn->connect_error) {
    echo json_encode(["success" => false, "error" => "Database connection failed"]);
    exit();
}

// Fetch the latest event
$sql = "SELECT title, description FROM current_events ORDER BY posted_at DESC LIMIT 1";
$result = $conn->query($sql);

if ($result->num_rows > 0) {
    $event = $result->fetch_assoc();
    echo json_encode(["success" => true, "event" => $event]);
} else {
    echo json_encode(["success" => false, "message" => "No latest events available"]);
}

// Close the connection
$conn->close();
?>
