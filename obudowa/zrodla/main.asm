partdown 2
assembly "Zhaga tester 16V and 24V" {
  use base = part("base.part")
  use lid = part("lid.part")
  joint close_lid = fixed(base.rim, lid.seat)
  check no_collisions()
}
