/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_radix.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/17 19:01:41 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/18 09:52:23 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

/*#include "push_swap.h"

static int	check_result(t_stack *a, t_stack *b)
{
	t_node	*current;
	int		expected;

	if (b->size != 0)
		return (0);
	current = a->top;
	expected = 0;
	while (current)
	{
		if (current->index != expected)
			return (0);
		current = current->next;
		expected++;
	}
	return (expected == a->size);
}

static int	run_test(int *values, int size)
{
	t_stack	a;
	t_stack	b;
	t_node	*node;
	int		i;
	int		result;

	ft_stack_init(&a);
	ft_stack_init(&b);
	i = 0;
	while (i < size)
	{
		node = ft_node_new(values[i]);
		if (!node)
		{
			ft_stack_clear(&a);
			return (0);
		}
		ft_stack_add_back(&a, node);
		i++;
	}
	ft_index_stack(&a);
	radix_sort(&a, &b);
	result = check_result(&a, &b);
	ft_stack_clear(&a);
	ft_stack_clear(&b);
	return (result);
}

int	main(void)
{
	int	test1[] = {3, 0, 2, 1};
	int	test2[] = {4, 3, 2, 1, 0};
	int	test3[] = {-10, 100, -50, 0};
	int	test4[] = {42, -42};
	int	test5[] = {42};
	int	test6[] = {0, 1, 2, 3, 4};
	int	test7[] = {9, 3, 7, 1, 8, 2, 6, 0, 5, 4};

	if (!run_test(test1, 4))
		return (write(2, "FAIL 1\n", 7), 1);
	if (!run_test(test2, 5))
		return (write(2, "FAIL 2\n", 7), 1);
	if (!run_test(test3, 4))
		return (write(2, "FAIL 3\n", 7), 1);
	if (!run_test(test4, 2))
		return (write(2, "FAIL 4\n", 7), 1);
	if (!run_test(test5, 1))
		return (write(2, "FAIL 5\n", 7), 1);
	if (!run_test(test6, 5))
		return (write(2, "FAIL 6\n", 7), 1);
	if (!run_test(test7, 10))
		return (write(2, "FAIL 7\n", 7), 1);
	write(1, "ALL TESTS PASSED\n", 17);

	return (0);
}
*/
