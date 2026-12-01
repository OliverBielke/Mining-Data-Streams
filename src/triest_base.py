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
		self.S:set[tuple[int]] = set()
		"The edge sample. "
		self.t = 0
		"The time. "
		self.tau = 0
		"Estimation of the global number of triangles. "
		self.tau_vert:dict[int, int] = {}
		"tau for each vertex. "



	def _update_counters(self, element:Element) -> None:
		"""Update the counters of the class. Returns None. 
		
		Args:
			element (Element): The element to update the counters with. """

		u, v = element.edge
		operator = element.operator
		N_uv = self._neighborhood(u).intersection(self._neighborhood(v))

		for base_vert in [u, v]:
			if base_vert not in self.tau_vert.keys():
				self.tau_vert[base_vert] = 0

		addition = operator * 1

		for vertex in N_uv:
	
			if vertex not in self.tau_vert.keys():
				self.tau_vert[vertex] = 0

			self.tau += addition
			self.tau_vert[vertex] += addition
			self.tau_vert[u] += addition
			self.tau_vert[v] += addition


	def _neighborhood(self, vertex:int) -> set[int]:
		"""Returns the neighborhood of a vertex within the edge sample. 
		
		Args:
			vertex (int): The vertex. 
		
		Returns:
			neighborhood (set[int]): The neighborhood of vertices. """

		neighborhood:set[int] = set()

		for edge in self.S:
			if edge[0] == vertex:
				neighborhood.add(edge[1])
			elif edge[1] == vertex:
				neighborhood.add(edge[0])

		return neighborhood


def test_counters():

	# --- TEST 1 ---

	triest_base = TriestBase(M=5)
	
	triest_base.S = {(1, 2), (2, 3), (1, 4), (2, 6), (1, 5), (1, 3)}

	element = Element(operator=1, u=1, v=2)

	triest_base._update_counters(element=element)

	assert triest_base.tau == 1
	assert triest_base.tau_vert[3] == 1
	assert triest_base.tau_vert[1] == 1
	assert triest_base.tau_vert[2] == 1

	# --- TEST 2 ---

	triest_base2 = TriestBase(M=5)
		
	triest_base2.S = {(1, 2), (2, 3), (1, 4), (2, 6), (1, 5)}

	element = Element(operator=1, u=1, v=2)

	triest_base2._update_counters(element=element)

	assert triest_base2.tau == 0
	assert triest_base2.tau_vert[1] == 0
	assert triest_base2.tau_vert[2] == 0

	# --- TEST 2 ---
	
	triest_base2 = TriestBase(M=5)
		
	triest_base2.S = {(1, 2), (2, 3), (1, 4), (2, 6), (1, 5), (1, 3), (2, 4)}

	element = Element(operator=1, u=1, v=2)

	triest_base2._update_counters(element=element)

	assert triest_base2.tau == 2
	assert triest_base2.tau_vert[1] == 2
	assert triest_base2.tau_vert[2] == 2
	assert triest_base2.tau_vert[3] == 1
	assert triest_base2.tau_vert[4] == 1
	

def test_neighborhood():

	triest_base = TriestBase(M=5)

	triest_base.S = {(1, 2), (2, 3), (1, 4), (2, 6), (1, 5)}

	assert triest_base._neighborhood(vertex=1) == {2, 4, 5}
	assert triest_base._neighborhood(vertex=2) == {1, 3, 6}
	assert triest_base._neighborhood(vertex=3) == {2}
	assert triest_base._neighborhood(vertex=4) == {1}
	assert triest_base._neighborhood(vertex=5) == {1}
	assert triest_base._neighborhood(vertex=6) == {2}
	assert triest_base._neighborhood(vertex=8) == set()



if __name__ == "__main__":
	test_counters()