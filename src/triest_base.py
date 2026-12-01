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



	def _update_counters(self, element:Element):

		u, v = element.edge
		N_uv = self._neighborhood(u).intersection(v)

		return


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
	test_neighborhood()