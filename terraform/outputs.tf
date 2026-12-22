output "container_id" {
  description = "ID of the Docker container"
  value       = docker_container.sign_service.id
}

output "service_url" {
  description = "URL of the service"
  value       = "http://localhost:${var.port}"
}