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

resource "docker_volume" "keys_data" {
  name = "sign-service-keys"
}

resource "docker_container" "sign_service" {
  image = docker_image.sign_service.image_id
  name  = var.container_name

  ports {
    internal = 8000
    external = var.port
  }

  volumes {
    container_path = "/app/keys"
    volume_name    = docker_volume.keys_data.name
  }

  restart = "unless-stopped"
}