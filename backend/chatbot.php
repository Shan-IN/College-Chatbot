<?php

header("Access-Control-Allow-Origin: *");  // Fix CORS issues
header("Content-Type: application/json");  // Set JSON response

$data = json_decode(file_get_contents("php://input"), true);

if (!$data || !isset($data["message"])) {
    echo json_encode(["error" => "Invalid request"]);
    exit;
}

$userMessage = strtolower($data["message"]);  // Get user message

// Simple response logic
$botResponse = "I'm not sure how to respond.";
if ($userMessage == "hello") {
    $botResponse = "Hi there! How can I help you?";
} elseif ($userMessage == "today's timetable") {
    $botResponse = "Please provide your role (student/staff).";
}

echo json_encode(["reply" => $botResponse]);  // Send JSON response
?>
