# Practical 12: describe the infrastructure as code - a network, Redis and N app containers
terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  host = var.docker_host
}

resource "docker_network" "lab" {
  name = "tf-lab"
}

resource "docker_image" "redis" {
  name         = "redis:7-alpine"
  keep_locally = true
}

resource "docker_container" "redis" {
  name  = "tf-redis"
  image = docker_image.redis.image_id
  networks_advanced {
    name = docker_network.lab.name
  }
}

resource "docker_container" "app" {
  count = var.app_count
  name  = "tf-app-${count.index + 1}"
  image = var.app_image
  env   = ["REDIS_URL=redis://tf-redis:6379", "APP_VERSION=${var.app_version}"]

  ports {
    internal = 3000
    external = var.base_port + count.index
  }
  networks_advanced {
    name = docker_network.lab.name
  }
  depends_on = [docker_container.redis]
}
