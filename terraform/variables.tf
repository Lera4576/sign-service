variable "container_name" {
  description = "Name of the Docker container"
  type        = string
  default     = "sign-service-container"
}

variable "port" {
  description = "Port to expose"
  type        = number
  default     = 8000
}