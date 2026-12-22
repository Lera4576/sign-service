terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0.2"
    }
  }
}

provider "docker" {}

resource "docker_image" "sign_service" {
  name         = "sign-service:latest"
  keep_locally = false

  build {
    context    = "${path.module}/.."
    dockerfile = "Dockerfile"
  }
}

resource "docker_container" "sign_service" {
  image = docker_image.sign_service.image_id
  name  = "sign-service-container"

  ports {
    internal = 8000
    external = 8000
  }

  volumes {
    container_path = "/app/keys"
    volume_name    = docker_volume.keys_data.name
  }

  restart = "unless-stopped"

  healthcheck {
    test         = ["CMD", "curl", "-f", "http://localhost:8000/health"]
    interval     = "10s"
    timeout      = "5s"
    retries      = 3
    start_period = "10s"
  }
}

resource "docker_volume" "keys_data" {
  name = "sign-service-keys"
}