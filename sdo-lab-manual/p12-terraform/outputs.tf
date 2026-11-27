output "app_urls" {
  description = "Where each app container can be opened"
  value       = [for c in docker_container.app : "http://localhost:${c.ports[0].external}"]
}

output "network" {
  value = docker_network.lab.name
}
