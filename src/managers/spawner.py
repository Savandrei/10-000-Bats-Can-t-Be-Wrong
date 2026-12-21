import random
import pygame
from src.entites.enemies import CaveBat, Batling, Plaguewing, StoneGargoyle, Shrieker, Dreadwing, FlowerBat

class Spawner:
	# defines the enemies that can be spawned, their unlock times and weights
	ENEMY_UNLOCKS = (
		(0, Batling, 20),
		(0, CaveBat, 20),
		(30, FlowerBat, 10),
		(60, Plaguewing, 10),
		(90, Shrieker, 10),
		(120, Dreadwing, 20),
		(150, StoneGargoyle, 10),
	)

	WAVE_INTERVAL = 20.0
	WAVE_SPAWN_INTERVAL = 0.03

	# spawns off-screen at set intervals
	def __init__(self, all_sprites, enemy_group, pickup_group, target_player):
		self.all_sprites = all_sprites
		self.enemy_group = enemy_group
		self.pickup_group = pickup_group
		self.target = target_player

		# timing and progression
		self.elapsed_time = 0.0
		self.ambient_timer = 0.0
		self.next_wave_time = 20.0
		self.wave_remaining = 0
		self.wave_spawn_timer = 0.0

	def get_perimeter_pos(self):
		screen_width, screen_height = pygame.display.get_surface().get_size()
		# calculates a random coordinate outside the screen boundaries
		side = random.choice(["top", "bottom", "left", "right"])
		offset = 50

		if side == "top":
			return random.randint(0, screen_width), -offset
		elif side == "bottom":
			return random.randint(0, screen_width), screen_height + offset
		elif side == "left":
			return -offset, random.randint(0, screen_height)
		else: # right
			return screen_width + offset, random.randint(0, screen_height)

	def spawn_enemy(self):
		# selects an enemy class based on elapsed time and their unlock weights
		available = [
			(enemy_class, weight)
			for unlock_time, enemy_class, weight in self.ENEMY_UNLOCKS
			if self.elapsed_time >= unlock_time
		]
		# randomly selects an enemy class based on their weights
		enemy_class = random.choices(
			[enemy for enemy, _ in available],
			weights=[weight for _, weight in available],
			k=1,
		)[0]

		enemy = enemy_class(
			pos=self.get_perimeter_pos(),
			target_player=self.target,
			all_sprites=self.all_sprites,
			pickup_group=self.pickup_group,
		)

		# health scaling depending on elapsed time, capped at 4x after 10 minutes
		health_scale = 1.0 + min(self.elapsed_time / 600.0, 3.0)
		enemy.max_health = round(enemy.max_health * health_scale)
		enemy.health = enemy.max_health

		self.all_sprites.add(enemy)
		self.enemy_group.add(enemy)

	def update(self, dt):
		# ticks the spawn timer and creates enemies
		self.elapsed_time += dt
		self.ambient_timer += dt

		while self.elapsed_time >= self.next_wave_time:
			# spawn a wave of enemies, increasing in size over time
			wave_size = 12 + min(int(self.elapsed_time // 90) * 5, 10)
			self.wave_remaining += wave_size
			self.next_wave_time += self.WAVE_INTERVAL

		# begin at 1 second apart, gradually reaching a 0.3-second minimum.
		ambient_interval = max(0.3, 1.0 - self.elapsed_time / 600.0)
		if self.ambient_timer >= ambient_interval:
			self.ambient_timer -= ambient_interval
			self.spawn_enemy()

		# spawn all the enemies at once with a small delay between them
		if self.wave_remaining > 0:
			self.wave_spawn_timer += dt
			while self.wave_spawn_timer >= self.WAVE_SPAWN_INTERVAL and self.wave_remaining > 0:
				self.wave_spawn_timer -= self.WAVE_SPAWN_INTERVAL
				self.spawn_enemy()
				self.wave_remaining -= 1
