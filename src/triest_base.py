import random
from tqdm import tqdm

class Element:

	def __init__(self, operator:int, u:int, v:int):
		"""Initialize the element. 
		
		Args:
			operator (int): The operator, either 1 or -1. 
			u (int): The first vertex. 
			v (int): The second vertex. """

		if operator != 1 and operator != -1:
			raise ValueError(f"Operator must be either 1 or -1, got the value: {operator}")

		self.operator = operator
		"The operator, either 1 or -1."
		self.edge = (u, v)
		"The edge. "


class TriestBase:

	def __init__(self, M:int):

		self.M = M
		"Number of edge samples in S. "
		self.S:list[tuple[int]] = []
		"The edge sample. "
		self.t = 0
		"The time. "
		self.tau = 0
		"Estimation of the global number of triangles. "
		self.tau_vert:dict[int, int] = {}
		"tau for each vertex. "

		self.neighborhoods: dict[int, set[int]] = {}

		self.rng = random.Random(42387298373)

	def main(self, stream: list[tuple[int]]) -> int:
		"""Initiates the streaming triest algorithm. \\
		**Resets all counters**"""
		self.S = []
		self.t = 0
		self.tau = 0
		self.tau_vert = {}

		pbar = tqdm(range(len(stream)))
		for i in pbar: # We are assuming addition operations ONLY
			edge = stream[i]
			element = Element(1, *edge)
			self.t += 1

			self._resoirvoir_sample(element)
			if i % 10 == 0: pbar.set_description(f"Tau: {self.tau}, scaled: {int(self._scaling_factor()*self.tau)}")
	
		return self._scaling_factor()*self.tau
			 
	def _scaling_factor(self):
		return max(1, (self.t*(self.t-1)*(self.t-2))/(self.M*(self.M-1)*(self.M-2)))
	
	def _update_counters(self, element:Element) -> None:
		"""Update the counters of the class. Returns None. 
		
		Args:
			element (Element): The element to update the counters with. """

		u, v = element.edge
		operator = element.operator
		# Get their common neighbors
		N_uv = self._neighborhood(u).intersection(self._neighborhood(v))

		# Add non-existent tau
		for base_vert in [u, v]:
			if base_vert not in self.tau_vert.keys():
				self.tau_vert[base_vert] = 0

		# Count the neighbors
		for vertex in N_uv:
	
			if vertex not in self.tau_vert.keys():
				self.tau_vert[vertex] = 0

			self.tau += operator

			self.tau_vert[vertex] += operator
			self.tau_vert[u] += operator
			self.tau_vert[v] += operator

			if operator == -1 and self.tau_vert[vertex] == 0:
				del self.tau_vert[vertex]


	def _neighborhood(self, vertex:int) -> set[int]:
		"""Returns the neighborhood of a vertex within the edge sample. 
		
		Args:
			vertex (int): The vertex. 
		
		Returns:
			neighborhood (set[int]): The neighborhood of vertices. """

		if vertex not in self.neighborhoods: 
			return set()	
		return self.neighborhoods[vertex]

	def _resoirvoir_sample(self, new_element: Element) -> bool:
		"""Takes a new edge and if t <= M then we return true.
		If t > M we with a M/t probability remove a random existing edge and return True.
		Else returns False.
		"""
		if self.t <= self.M:
			self.S.append(new_element.edge)
			self._update_neighborhoods(new_element) # Adding new one
			self._update_counters(new_element)
			return True
		elif self.rng.random() < self.M/self.t:
			# Remove existing edge
			rnd_idx = self.rng.randint(0, len(self.S)-1)
			rnd_edge = self.S[rnd_idx]
			old_element = Element(-1, *rnd_edge)
			
			self._update_neighborhoods(old_element) # Removing edge
			self._update_counters(old_element)

			self.S[rnd_idx] = new_element.edge
			self._update_neighborhoods(new_element) # Adding new one
			self._update_counters(new_element)
			return True
		
		return False

	def _update_neighborhoods(self, element: Element):
		if element.operator not in (1, -1):
			raise ValueError("Operator needs to be in 1 or -1") 
		u, v = element.edge
		if element.operator == 1:
			if u not in self.neighborhoods: self.neighborhoods[u] = set()
			self.neighborhoods[u].add(v)
			if v not in self.neighborhoods: self.neighborhoods[v] = set()
			self.neighborhoods[v].add(u)
		else: 
			self.neighborhoods[u].remove(v)
			if len(self.neighborhoods[u]) == 0: del self.neighborhoods[u]
			self.neighborhoods[v].remove(u)
			if len(self.neighborhoods[v]) == 0: del self.neighborhoods[v]
			

	

def test_counters():

	# --- TEST 1 ---

	triest_base = TriestBase(M=5)
	
	edges = {(1, 2), (2, 3), (1, 4), (2, 6), (1, 5), (1, 3)}
	for edge in edges:
			triest_base._update_neighborhoods(Element(1, *edge))
	element = Element(operator=1, u=1, v=2)

	triest_base._update_counters(element=element)

	assert triest_base.tau == 1
	assert triest_base.tau_vert[3] == 1
	assert triest_base.tau_vert[1] == 1
	assert triest_base.tau_vert[2] == 1

	# --- TEST 2 ---

	triest_base2 = TriestBase(M=5)
		
	edges = {(1, 2), (2, 3), (1, 4), (2, 6), (1, 5)}
	for edge in edges:
		triest_base2._update_neighborhoods(Element(1, *edge))
	element = Element(operator=1, u=1, v=2)

	triest_base2._update_counters(element=element)

	assert triest_base2.tau == 0
	assert triest_base2.tau_vert[1] == 0
	assert triest_base2.tau_vert[2] == 0

	# --- TEST 2 ---
	
	triest_base2 = TriestBase(M=5)
		
	edges = {(1, 2), (2, 3), (1, 4), (2, 6), (1, 5), (1, 3), (2, 4)}
	for edge in edges:
		triest_base2._update_neighborhoods(Element(1, *edge))
	
	element = Element(operator=1, u=1, v=2)

	triest_base2._update_counters(element=element)

	assert triest_base2.tau == 2
	assert triest_base2.tau_vert[1] == 2
	assert triest_base2.tau_vert[2] == 2
	assert triest_base2.tau_vert[3] == 1
	assert triest_base2.tau_vert[4] == 1

	# --- TEST 2 ---
		
	triest_base2 = TriestBase(M=5)
		
	edges = {(1, 2), (2, 3), (1, 4), (2, 6), (1, 5), (1, 3), (2, 4)}
	for edge in edges:
		triest_base2._update_neighborhoods(Element(1, *edge))
	
	element = Element(operator=-1, u=1, v=2)

	triest_base2._update_counters(element=element)

	assert triest_base2.tau == -2
	assert triest_base2.tau_vert[1] == -2
	assert triest_base2.tau_vert[2] == -2
	assert triest_base2.tau_vert[3] == -1
	assert triest_base2.tau_vert[4] == -1
	

def test_neighborhood():

	triest_base = TriestBase(M=5)

	edges = {(1, 2), (2, 3), (1, 4), (2, 6), (1, 5)}
	for edge in edges:
		triest_base._update_neighborhoods(Element(1, *edge))

	assert triest_base._neighborhood(vertex=1) == {2, 4, 5}
	assert triest_base._neighborhood(vertex=2) == {1, 3, 6}
	assert triest_base._neighborhood(vertex=3) == {2}
	assert triest_base._neighborhood(vertex=4) == {1}
	assert triest_base._neighborhood(vertex=5) == {1}
	assert triest_base._neighborhood(vertex=6) == {2}
	assert triest_base._neighborhood(vertex=8) == set()

def test_main():
	triest = TriestBase(M=3)
	stream = [(1, 2), (2, 3), (3, 1)]
	assert triest.main(stream) == 1

	triest = TriestBase(M=6)
	stream = [(1, 2), (2, 3), (3, 1), (1, 4), (3, 4)]
	assert triest.main(stream) == 2

	triest = TriestBase(M=7)
	stream = [(1, 2), (2, 3), (3, 1), (1, 4), (3, 4), (4, 2)]
	assert triest.main(stream) == 4


if __name__ == "__main__":
	test_neighborhood()
	test_counters()
	test_main()
