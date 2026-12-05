variable "image" {
  description = "The Docker image of my notes service."
  type        = string
  default     = "ghcr.io/rntyerbolatov/notes-api:68eab69ff7305c1a4ba10498ba2132903d35cb0a"
}

variable "internal_port" {
  description = "The port my service listens on inside the container - the contract's PORT"
  type        = number
  default     = 8080
}

variable "host_port" {
  description = "The port on my laptop: http://localhost:<host_port>/healthz"
  type        = number
  default     = 8080
}

variable "restart_policy" {
  description = "What Docker does when my service exits: no, on-failure, always or unless-stopped"
  type        = string
  default     = "no"
}
