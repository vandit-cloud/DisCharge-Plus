variable "docker_host" {
  description = "Docker Engine endpoint"
  type        = string
  default     = "unix:///var/run/docker.sock"
}

variable "app_image" {
  description = "Image built in Practical 6"
  type        = string
  default     = "ait-devops-demo:1.0"
}

variable "app_version" {
  type    = string
  default = "1.0.0"
}

variable "app_count" {
  description = "How many app containers to run"
  type        = number
  default     = 2
}

variable "base_port" {
  description = "Port on the PC for the first app container"
  type        = number
  default     = 8091
}
