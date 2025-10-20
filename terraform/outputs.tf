output "instance_public_ip" {
  description = "Public IP of the server"
  value       = aws_eip.app_server.public_ip
}

output "ssh_command" {
  description = "SSH command to connect"
  value       = "ssh -i ~/.ssh/${var.key_name}.pem ubuntu@${aws_eip.app_server.public_ip}"
}

output "app_url" {
  description = "Application URL"
  value       = "http://${aws_eip.app_server.public_ip}"
}
