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
		self.edge = (u, v)


class TriestBase:

	def __init__(self):
		pass


	def _update_counters(self, element):
		pass



if __name__ == "__main__":
	pass